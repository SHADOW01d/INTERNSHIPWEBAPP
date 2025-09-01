import os
import tempfile
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import HttpResponse
from django.conf import settings
from django.utils import timezone
from docx import Document
import pythoncom
import subprocess
import uuid

from .models import LogbookTemplate, StudentLogbook
from .forms import LogbookTemplateForm

@login_required
def template_list(request):
    templates = LogbookTemplate.objects.filter(is_active=True)
    return render(request, 'logbook/template_list.html', {'templates': templates})

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def upload_template(request):
    if request.method == 'POST':
        form = LogbookTemplateForm(request.POST, request.FILES)
        if form.is_valid():
            template = form.save(commit=False)
            template.created_by = request.user
            template.save()
            messages.success(request, 'Logbook template uploaded successfully!')
            return redirect('logbook:template_list')
    else:
        form = LogbookTemplateForm()
    return render(request, 'logbook/upload_template.html', {'form': form})

@login_required
def download_template(request, template_id):
    template = get_object_or_404(LogbookTemplate, id=template_id)
    if not template.word_file:
        messages.error(request, 'Template file not found.')
        return redirect('logbook:template_list')
    
    file_path = template.word_file.path
    if not os.path.exists(file_path):
        messages.error(request, 'Template file not found on server.')
        return redirect('logbook:template_list')
        
    with open(file_path, 'rb') as file:
        response = HttpResponse(
            file.read(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        filename = os.path.basename(template.word_file.name)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

@login_required
def edit_logbook(request, template_id):
    template = get_object_or_404(LogbookTemplate, id=template_id)
    student_logbook, created = StudentLogbook.objects.get_or_create(
        student=request.user,
        template=template,
        defaults={'status': 'draft'}
    )

    if request.method == 'POST':
        if 'word_file' in request.FILES:
            student_logbook.word_file = request.FILES['word_file']
            student_logbook.status = 'draft'
            student_logbook.save()
            messages.success(request, 'Logbook updated successfully!')
            return redirect('logbook:edit_logbook', template_id=template_id)

    return render(request, 'logbook/edit_logbook.html', {
        'template': template,
        'student_logbook': student_logbook
    })

def convert_docx_to_pdf_simple(docx_path):
    """
    Improved PDF conversion using multiple methods for best quality output
    """
    try:
        # First attempt: Try using pandoc for high-quality conversion
        try:
            import pypandoc
            import tempfile
            import os
            from io import BytesIO
            
            # Create a temporary file for the PDF output
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_pdf:
                temp_pdf_path = temp_pdf.name
            
            # Convert using pandoc with basic settings (no LaTeX dependency)
            pypandoc.convert_file(
                docx_path, 
                'pdf', 
                outputfile=temp_pdf_path,
                extra_args=[
                    '--variable', 'geometry:margin=1in',  # Set margins
                    '--variable', 'fontsize=12pt',  # Set font size
                    '--preserve-tabs',  # Preserve tab formatting
                    '--standalone'  # Create standalone document
                ]
            )
            
            # Read the PDF file into a buffer
            with open(temp_pdf_path, 'rb') as pdf_file:
                pdf_content = BytesIO(pdf_file.read())
            
            # Clean up the temporary file
            os.unlink(temp_pdf_path)
            
            return pdf_content
            
        except Exception as pandoc_error:
            print(f"Pandoc conversion failed: {str(pandoc_error)}. Trying Microsoft Word COM...")
            
            # Second attempt: Try using Microsoft Word COM interface on Windows
            try:
                import sys
                import os
                import tempfile
                from io import BytesIO
                
                if sys.platform.startswith('win'):
                    # Import win32com which includes pythoncom
                    import win32com.client
                    # Initialize COM objects for Word
                    win32com.client.pythoncom.CoInitialize()
                    try:
                        # Create a unique ID for this conversion to avoid conflicts
                        conversion_id = str(uuid.uuid4())
                        
                        # Create a temporary file for the PDF output
                        temp_pdf_path = os.path.join(tempfile.gettempdir(), f"convert_{conversion_id}.pdf")
                        
                        # Use Word COM interface (17 = PDF format)
                        word = win32com.client.Dispatch('Word.Application')
                        word.Visible = False
                        
                        # Open the document and save as PDF
                        doc = word.Documents.Open(docx_path)
                        doc.SaveAs(temp_pdf_path, FileFormat=17)
                        doc.Close()
                        word.Quit()
                        
                        # Read the PDF file into a buffer
                        with open(temp_pdf_path, 'rb') as pdf_file:
                            pdf_content = BytesIO(pdf_file.read())
                        
                        # Clean up the temporary file
                        os.unlink(temp_pdf_path)
                        
                        return pdf_content
                    finally:
                        win32com.client.pythoncom.CoUninitialize()
                else:
                    # Not on Windows, skip to next method
                    raise Exception("Not running on Windows, skipping COM interface")
                    
            except Exception as win_error:
                print(f"Windows COM conversion failed: {str(win_error)}. Trying docx2pdf...")
                
                # Third attempt: Use docx2pdf as fallback
                try:
                    from docx2pdf import convert
                    import os
                    import tempfile
                    from io import BytesIO
                    
                    # Create a temporary file for the PDF output
                    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_pdf:
                        temp_pdf_path = temp_pdf.name
                    
                    # Convert the Word document to PDF
                    convert(docx_path, temp_pdf_path)
                    
                    # Read the PDF file into a buffer
                    with open(temp_pdf_path, 'rb') as pdf_file:
                        pdf_content = BytesIO(pdf_file.read())
                    
                    # Clean up the temporary file
                    os.unlink(temp_pdf_path)
                    
                    return pdf_content
                    
                except Exception as docx2pdf_error:
                    print(f"docx2pdf conversion failed: {str(docx2pdf_error)}. Creating simple PDF.")
                    
                    # Final fallback: Create a simple PDF with a message
                    from io import BytesIO
                    from reportlab.pdfgen import canvas
                    from reportlab.lib.pagesizes import letter
                    import os
                    from datetime import datetime
                    
                    buffer = BytesIO()
                    p = canvas.Canvas(buffer, pagesize=letter)
                    p.setFont("Helvetica-Bold", 16)
                    
                    # Title
                    p.drawString(100, 750, "Internship Logbook")
                    p.setFont("Helvetica", 12)
                    
                    # File info
                    p.drawString(100, 700, f"Original Document: {os.path.basename(docx_path)}")
                    p.drawString(100, 680, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                    p.drawString(100, 660, "Note: This PDF is a placeholder.")
                    p.drawString(100, 640, "Please download the original Word document for full content.")
                    p.drawString(100, 620, "The system was unable to create an exact PDF copy.")
                    p.drawString(100, 600, "Multiple conversion methods were attempted without success.")
                    
                    p.showPage()
                    p.save()
                    buffer.seek(0)
                    return buffer
    
    except Exception as e:
        # Fallback: Create a simple PDF with basic info
        from io import BytesIO
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        import os
        from datetime import datetime
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.setFont("Helvetica-Bold", 16)
        
        # Title
        p.drawString(100, 750, "Internship Logbook")
        p.setFont("Helvetica", 12)
        
        # File info
        p.drawString(100, 700, f"File: {os.path.basename(docx_path)}")
        p.drawString(100, 680, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        p.drawString(100, 660, "Note: This is a placeholder PDF.")
        p.drawString(100, 640, "The actual Word document should be downloaded and reviewed.")
        
        p.showPage()
        p.save()
        buffer.seek(0)
        return buffer

from fpdf import FPDF
import os

@login_required
def convert_to_pdf(request, logbook_id):
    student_logbook = get_object_or_404(StudentLogbook, id=logbook_id, student=request.user)
    
    if not student_logbook.word_file:
        messages.error(request, 'Please upload your logbook document first!')
        return redirect('logbook:edit_logbook', template_id=student_logbook.template.id)
    
    try:
        # Convert the Word document to PDF using the same function used for submission
        word_file_path = student_logbook.word_file.path
        pdf_content = convert_docx_to_pdf_simple(word_file_path)
        
        # Create a PDF response
        response = HttpResponse(content_type='application/pdf')
        filename = f"{student_logbook.template.name}_{request.user.username}_confirmation.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Write the PDF content to the response
        pdf_content.seek(0)
        response.write(pdf_content.read())
        
        return response
    except Exception as e:
        messages.error(request, f'PDF generation failed: {str(e)}')
        return redirect('logbook:edit_logbook', template_id=student_logbook.template.id)
@login_required
def submit_logbook(request, logbook_id):
    student_logbook = get_object_or_404(StudentLogbook, id=logbook_id, student=request.user)
    
    if not student_logbook.word_file:
        messages.error(request, 'Please upload your logbook document before submitting!')
        return redirect('logbook:edit_logbook', template_id=student_logbook.template.id)
    
    # Try to create PDF if it doesn't exist
    if not student_logbook.pdf_file:
        try:
            word_file_path = student_logbook.word_file.path
            pdf_content = convert_docx_to_pdf_simple(word_file_path)
            pdf_filename = f'{student_logbook.template.name}_{request.user.username}_submitted.pdf'
            student_logbook.pdf_file.save(pdf_filename, pdf_content)
            messages.success(request, 'PDF confirmation generated successfully!')
        except Exception as e:
            messages.warning(request, f'PDF conversion failed, but submission continued: {str(e)}')
    
    student_logbook.status = 'submitted'
    student_logbook.submitted_at = timezone.now()
    student_logbook.save()
    
    messages.success(request, 'Logbook submitted successfully for review!')
    return redirect('accounts:dashboard')

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser or hasattr(u, 'supervisor_profile'))
def review_logbooks(request):
    logbooks = StudentLogbook.objects.filter(status='submitted')
    return render(request, 'logbook/review_list.html', {'logbooks': logbooks})

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser or hasattr(u, 'supervisor_profile'))
def review_logbook(request, logbook_id):
    logbook = get_object_or_404(StudentLogbook, id=logbook_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        feedback = request.POST.get('feedback', '')
        
        if action == 'approve':
            logbook.status = 'approved'
            logbook.supervisor_feedback = feedback
            messages.success(request, 'Logbook approved successfully!')
        elif action == 'reject':
            logbook.status = 'changes_requested'
            logbook.supervisor_feedback = feedback
            messages.success(request, 'Logbook returned for changes!')
        
        logbook.reviewed_at = timezone.now()
        logbook.save()
        
        return redirect('logbook:review_logbooks')
    
    return render(request, 'logbook/review_logbook.html', {'logbook': logbook})