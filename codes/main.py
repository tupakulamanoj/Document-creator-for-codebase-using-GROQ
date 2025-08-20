


# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import FileResponse  # Add this import
# import tempfile
# import shutil
# import os
# import json
# from typing import List
# from pdf_sample import crew_setup
# from script import TemplateFiller

# app = FastAPI()

# # Supported extensions
# SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".txt")

# @app.post("/upload/")
# async def upload_files(files: List[UploadFile] = File(...), audience_type: str = "external"):
#     saved_file_paths = []

#     # Validate and save uploaded files
#     for file in files:
#         ext = os.path.splitext(file.filename)[1].lower()
#         if ext not in SUPPORTED_EXTENSIONS:
#             raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.filename}")

#         with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
#             shutil.copyfileobj(file.file, tmp)
#             saved_file_paths.append(tmp.name)

#     try:
#         # Process files
#         crew = crew_setup(saved_file_paths, audience_type)
#         result = crew.kickoff()

#         # Handle different possible result types
#         if hasattr(result, 'raw_output'):  # If CrewOutput has raw_output attribute
#             markdown_content = result.raw_output
#         elif hasattr(result, 'raw'):     # If CrewOutput has raw attribute
#             markdown_content = result.raw
#         elif isinstance(result, str):     # If it's just a string
#             markdown_content = result
#         else:
#             markdown_content = str(result)  # Fallback to string representation

#         # Clean markdown content if needed
#         if markdown_content.startswith('```markdown') and markdown_content.endswith('```'):
#             markdown_content = markdown_content[11:-3].strip()
#         elif markdown_content.startswith('```json') and markdown_content.endswith('```'):
#             markdown_content = markdown_content[7:-3].strip()

#         # Try to parse as JSON if it looks like JSON
#         json_content = None
#         try:
#             json_content = json.loads(markdown_content)
#         except json.JSONDecodeError:
#             pass  # Not JSON, continue with markdown

#         # Create a temporary file for the presentation
#         with tempfile.NamedTemporaryFile(suffix=".pptx", delete=False) as tmp_ppt:
#             ppt_path = tmp_ppt.name

#         try:
#             filler = TemplateFiller(
#                 template_path="your_template.pptx",
#                 output_path=ppt_path  # Use our temporary file path
#             )
            
#             # Use JSON content if available, otherwise use markdown
#             content_to_fill = json_content if json_content else markdown_content
#             print(content_to_fill)
#             filler.load_content_from_variable(content_to_fill)
#             success = filler.fill_slides()
            
#             if success:
#                 # Return the file for download
#                 return FileResponse(
#                     path=ppt_path,
#                     filename="generated_presentation.pptx",
#                     media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
#                 )
#             else:
#                 os.remove(ppt_path)  # Clean up the failed PPT file
#                 return {
#                     "message": "Analysis completed but presentation creation failed",
#                     "analysis": json_content if json_content else markdown_content,
#                     "error": "Presentation generation failed without specific error"
#                 }
#         except Exception as filler_error:
#             if os.path.exists(ppt_path):
#                 os.remove(ppt_path)  # Clean up the failed PPT file
#             return {
#                 "message": "Analysis completed but presentation creation failed",
#                 "analysis": json_content if json_content else markdown_content,
#                 "error": f"Presentation generation error: {str(filler_error)}"
#             }

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")

#     finally:
#         # Cleanup temp files
#         for path in saved_file_paths:
#             if os.path.exists(path):
#                 os.remove(path)






from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse  # Add this import
import tempfile
import shutil
import os
import json
from typing import List
from pdf_sample import crew_setup
from script import TemplateFiller

app = FastAPI()

# Supported extensions
SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".txt")

@app.post("/upload/")
async def upload_files(
    files: List[UploadFile] = File(...), 
    audience_type: str = "external",
    template_id: int = 1  # Default to template 1 if not specified
):
    saved_file_paths = []

    # Validate template ID and select template
    if template_id not in {1, 2, 3, 4}:
        raise HTTPException(status_code=400, detail="Invalid template ID. Must be 1, 2, 3, or 4")
    
    template_path = f"template_{template_id}.pptx"
    
    # Check if template file exists
    if not os.path.exists(template_path):
        raise HTTPException(status_code=400, detail=f"Template file not found: {template_path}")

    # Validate and save uploaded files
    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.filename}")

        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            shutil.copyfileobj(file.file, tmp)
            saved_file_paths.append(tmp.name)

    try:
        # Process files
        crew = crew_setup(saved_file_paths, audience_type)
        result = crew.kickoff()

        # Handle different possible result types
        if hasattr(result, 'raw_output'):  # If CrewOutput has raw_output attribute
            markdown_content = result.raw_output
        elif hasattr(result, 'raw'):     # If CrewOutput has raw attribute
            markdown_content = result.raw
        elif isinstance(result, str):     # If it's just a string
            markdown_content = result
        else:
            markdown_content = str(result)  # Fallback to string representation

        # Clean markdown content if needed
        if markdown_content.startswith('```markdown') and markdown_content.endswith('```'):
            markdown_content = markdown_content[11:-3].strip()
        elif markdown_content.startswith('```json') and markdown_content.endswith('```'):
            markdown_content = markdown_content[7:-3].strip()

        # Try to parse as JSON if it looks like JSON
        json_content = None
        try:
            json_content = json.loads(markdown_content)
        except json.JSONDecodeError:
            pass  # Not JSON, continue with markdown

        # Create a temporary file for the presentation
        with tempfile.NamedTemporaryFile(suffix=".pptx", delete=False) as tmp_ppt:
            ppt_path = tmp_ppt.name

        try:
            filler = TemplateFiller(
                template_path=template_path,
                output_path=ppt_path
            )
            
            # Load template first
            filler.load_template()
            
            # Then load content
            content_to_fill = json_content if json_content else markdown_content
            print("Content type:", type(content_to_fill))
            filler.load_content_from_variable(content_to_fill)
            
            # Then fill slides
            success = filler.fill_slides()
            
            if success:
                return FileResponse(
                    path=ppt_path,
                    filename="generated_presentation.pptx",
                    media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )
            else:
                os.remove(ppt_path)
                return {
                    "message": "Presentation creation failed",
                    "analysis": content_to_fill,
                    "error": "Slide filling returned False"
                }
        except Exception as filler_error:
            if os.path.exists(ppt_path):
                os.remove(ppt_path)  # Clean up the failed PPT file
            return {
                "message": "Analysis completed but presentation creation failed",
                "analysis": json_content if json_content else markdown_content,
                "error": f"Presentation generation error: {str(filler_error)}"
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")

    finally:
        # Cleanup temp files
        for path in saved_file_paths:
            if os.path.exists(path):
                os.remove(path)