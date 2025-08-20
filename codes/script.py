# import json
# import os
# from pptx import Presentation
# from pptx.util import Pt
# from pptx.dml.color import RGBColor
# from pptx.enum.text import PP_ALIGN

# class TemplateFiller:
#     def __init__(self, template_path, output_path="filled_presentation.pptx"):
#         self.template_path = template_path
#         self.output_path = output_path
#         self.presentation = None
#         self.layout_content = {}
        
#     def load_template(self):
#         if not os.path.exists(self.template_path):
#             raise FileNotFoundError(f"Template file '{self.template_path}' not found.")
        
#         self.presentation = Presentation(self.template_path)
#         print(f"Loaded template: {self.template_path}")
#         print(f"Template has {len(self.presentation.slides)} slides")
    
#     def load_content(self, content_file):
#         if not os.path.exists(content_file):
#             raise FileNotFoundError(f"Content file '{content_file}' not found.")
        
#         with open(content_file, 'r', encoding='utf-8') as file:
#             self.layout_content = json.load(file).get("layout_content", {})
#         print(f"Loaded content from: {content_file}")
    
#     def load_content_from_variable(self, content_data):
#         """Load content from a variable instead of a file"""
#         if isinstance(content_data, str):
#             self.layout_content = json.loads(content_data).get("layout_content", {})
#         else:
#             self.layout_content = content_data.get("layout_content", {})
#         print("Loaded content from variable")
    
#     def find_placeholder(self, slide, placeholder_type):
#         """Find placeholder by type (title/content)"""
#         try:
#             for shape in slide.shapes:
#                 if not shape.has_text_frame:
#                     continue
                
#                 if placeholder_type == "title":
#                     if shape.name.lower().startswith("title"):
#                         return shape
#                 elif placeholder_type == "content":
#                     if shape.name.lower().startswith("content"):
#                         return shape
            
#             for placeholder in slide.placeholders:
#                 if hasattr(placeholder, 'placeholder_format'):
#                     if placeholder_type == "title" and placeholder.placeholder_format.type == 1:
#                         return placeholder
#                     elif placeholder_type == "content" and placeholder.placeholder_format.type == 2:
#                         return placeholder
            
#             return None
#         except Exception as e:
#             print(f"Error finding placeholder: {e}")
#             return None
    
#     def add_speaker_notes(self, slide, notes_text):
#         """Add speaker notes to a slide"""
#         try:
#             if not notes_text:
#                 return
            
#             text_frame = slide.notes_slide.notes_text_frame
#             text_frame.clear()
            
#             # Add the notes text
#             p = text_frame.paragraphs[0]
#             p.text = notes_text
            
#             # Format the notes text
#             for paragraph in text_frame.paragraphs:
#                 if paragraph.font:
#                     paragraph.font.size = Pt(12)
#                     paragraph.font.name = 'Calibri'
            
#             print("  ✓ Added speaker notes")
#         except Exception as e:
#             print(f"Error adding speaker notes: {e}")
    
#     def fill_text_placeholder(self, placeholder, content, is_title=False, is_secondary_headline=False):
#         try:
#             if not placeholder or not hasattr(placeholder, 'text_frame'):
#                 return False
            
#             text_frame = placeholder.text_frame
#             text_frame.clear()
            
#             if isinstance(content, list):
#                 if content:
#                     text_frame.text = content[0]
#                     for item in content[1:]:
#                         p = text_frame.add_paragraph()
#                         p.text = item
#                         p.level = 0
#             else:
#                 text_frame.text = str(content)
            
#             for paragraph in text_frame.paragraphs:
#                 if paragraph.font:
#                     if is_title:
#                         paragraph.font.bold = False
#                         paragraph.font.size = Pt(36)
#                         paragraph.font.name = 'Barlow'
#                         paragraph.font.all_caps = True
#                         paragraph.font.color.rgb = RGBColor(42, 92, 170)
#                     elif is_secondary_headline:
#                         paragraph.font.bold = True
#                         paragraph.font.size = Pt(15)
#                         paragraph.font.name = 'Barlow'
#                         paragraph.font.all_caps = True
#                         paragraph.font.color.rgb = RGBColor(42, 92, 170)
#                     else:
#                         paragraph.font.size = Pt(18)
#                         paragraph.font.name = 'Barlow'
#                         paragraph.font.color.rgb = RGBColor(255, 255, 255)
            
#             return True
#         except Exception as e:
#             print(f"Error filling text placeholder: {e}")
#             return False
        
#     def remove_unused_slides(self, used_slide_indices):
#         if not self.presentation or not self.presentation.slides:
#             return
        
#         total_slides = len(self.presentation.slides)
#         last_slide_index = total_slides - 1
        
#         slides_to_delete = [
#             i for i in range(total_slides) 
#             if i not in used_slide_indices and i != last_slide_index
#         ]
        
#         for slide_index in sorted(slides_to_delete, reverse=True):
#             try:
#                 xml_slides = self.presentation.slides._sldIdLst
#                 slides = list(xml_slides)
#                 xml_slides.remove(slides[slide_index])
#                 print(f"Removed unused slide at index {slide_index}")
#             except Exception as e:
#                 print(f"Error removing slide {slide_index}: {e}")
    
#     def fill_slides(self):
#         if not self.presentation:
#             self.load_template()
        
#         if not self.layout_content:
#             raise ValueError("Content not loaded. Call load_content() first.")
        
#         print("\n=== FILLING TEMPLATE ===")
#         used_slide_indices = []
        
#         # Process TITLE slide
#         if "TITLE" in self.layout_content and len(self.presentation.slides) > 0:
#             title_content = self.layout_content["TITLE"][0]
#             slide = self.presentation.slides[0]
#             self._fill_title_slide(slide, title_content)
#             used_slide_indices.append(0)
        
#         # Process Agenda slide
#         if "Agenda" in self.layout_content and len(self.presentation.slides) > 1:
#             agenda_content = self.layout_content["Agenda"][0]
#             slide = self.presentation.slides[1]
#             self._fill_agenda_slide(slide, agenda_content)
#             used_slide_indices.append(1)
        
#         # Process titleandcontent slides
#         if "titleandcontent" in self.layout_content:
#             for i, content in enumerate(self.layout_content["titleandcontent"], start=2):
#                 if i >= len(self.presentation.slides):
#                     print(f"Warning: Not enough slides for all content. Stopped at slide {i}")
#                     break
#                 slide = self.presentation.slides[i]
#                 self._fill_title_content_slide(slide, content)
#                 used_slide_indices.append(i)
        
#         # Process ThankYou slide
#         if "ThankYou" in self.layout_content and self.presentation.slides:
#             thank_you_content = self.layout_content["ThankYou"][0]
#             last_slide = self.presentation.slides[-1]
#             self._fill_thank_you_slide(last_slide, thank_you_content)
#             used_slide_indices.append(len(self.presentation.slides) - 1)
        
#         self.remove_unused_slides(used_slide_indices)
#         self.presentation.save(self.output_path)
#         print("\n=== COMPLETED ===")
#         print(f"Presentation saved to: {self.output_path}")
#         return True
    
#     def _fill_title_slide(self, slide, content):
#         print(f"\nProcessing Title Slide: {content.get('title', '')}")
#         title_placeholder = self.find_placeholder(slide, "title")
#         if title_placeholder and content.get("title"):
#             self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
#             print("  ✓ Filled title")
        
#         # Add speaker notes if available
#         if "speaker_notes" in content:
#             self.add_speaker_notes(slide, content["speaker_notes"])
    
#     def _fill_agenda_slide(self, slide, content):
#         print(f"\nProcessing Agenda Slide: {content.get('title', '')}")
#         title_placeholder = self.find_placeholder(slide, "title")
#         content_placeholder = self.find_placeholder(slide, "content")
        
#         if title_placeholder and content.get("title"):
#             self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
#             print("  ✓ Filled agenda title")
        
#         if content_placeholder and content.get("content"):
#             self.fill_text_placeholder(content_placeholder, content["content"])
#             print(f"  ✓ Filled agenda content ({len(content['content'])} items)")
        
#         # Add speaker notes if available
#         if "speaker_notes" in content:
#             self.add_speaker_notes(slide, content["speaker_notes"])
    
#     def _fill_title_content_slide(self, slide, content):
#         print(f"\nProcessing Content Slide: {content.get('title', '')}")
#         title_placeholder = self.find_placeholder(slide, "title")
#         content_placeholder = self.find_placeholder(slide, "content")
        
#         if title_placeholder and content.get("title"):
#             self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
#             print("  ✓ Filled slide title")
        
#         if content_placeholder and content.get("content"):
#             is_secondary = "AREAS OF FOCUS" in content.get("content", [""])[0]
#             self.fill_text_placeholder(content_placeholder, content["content"], 
#                                     is_secondary_headline=is_secondary)
#             print(f"  ✓ Filled slide content ({len(content['content'])} points)")
        
#         # Add speaker notes if available
#         if "speaker_notes" in content:
#             self.add_speaker_notes(slide, content["speaker_notes"])
        
#     def _fill_thank_you_slide(self, slide, content):
#         print(f"\nProcessing Thank You Slide: {content.get('title', '')}")
#         title_placeholder = self.find_placeholder(slide, "title")
#         content_placeholder = self.find_placeholder(slide, "content")
        
#         if title_placeholder and content.get("title"):
#             self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
#             print("  ✓ Filled thank you title")
        
#         if content_placeholder and content.get("content"):
#             self.fill_text_placeholder(content_placeholder, content["content"])
#             print(f"  ✓ Filled contact information ({len(content['content'])} items)")
        
#         # Add speaker notes if available
#         if "speaker_notes" in content:
#             self.add_speaker_notes(slide, content["speaker_notes"])


# def main():
#     # Initialize the template filler
#     filler = TemplateFiller(
#         template_path="template_1.pptx",
#         output_path="filled_presentation.pptx"
#     )
    
#     # Load your content JSON
#     filler.load_content(r"C:\Users\T Manoj\Desktop\ppt_maker\backend\layout_slide_data.json")
    
#     # Fill the slides
#     success = filler.fill_slides()
    
#     if success:
#         print("Presentation created successfully with speaker notes!")
#     else:
#         print("Failed to create presentation. Check error messages above.")


# if __name__ == "__main__":
#     main()

import json
import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

class TemplateFiller:
    def __init__(self, template_path, output_path="filled_presentation.pptx"):
        self.template_path = template_path
        self.output_path = output_path
        self.presentation = None
        self.layout_content = {}
        self.template_type = 1  # Default to template 1
        
    def load_template(self):
        if not os.path.exists(self.template_path):
            raise FileNotFoundError(f"Template file '{self.template_path}' not found.")
        
        self.presentation = Presentation(self.template_path)
        
        # Detect template type based on filename
        if "template_1" in os.path.basename(self.template_path).lower():
            self.template_type = 1
        elif "template_2" in os.path.basename(self.template_path).lower():
            self.template_type = 2
            
        print(f"Loaded template: {self.template_path} (Type {self.template_type})")
        print(f"Template has {len(self.presentation.slides)} slides")
        return self
    
    def load_content(self, content_file):
        if not os.path.exists(content_file):
            raise FileNotFoundError(f"Content file '{content_file}' not found.")
        
        with open(content_file, 'r', encoding='utf-8') as file:
            content_data = json.load(file)
            self.layout_content = content_data.get("layout_content", {})
            if not self.layout_content:
                # Try to construct layout_content from analysis data
                self._construct_layout_from_analysis(content_data)
        print(f"Loaded content from: {content_file}")
        return self
    
    def _construct_layout_from_analysis(self, analysis_data):
        """Construct layout_content from analysis data if not in standard format"""
        if "analysis" in analysis_data and "slides" in analysis_data["analysis"]:
            self.layout_content = {
                "TITLE": [{
                    "title": analysis_data["analysis"].get("presentation_title", "Presentation Title"),
                    "speaker_notes": ""
                }],
                "Agenda": [{
                    "title": "Agenda",
                    "content": [slide["title"] for slide in analysis_data["analysis"]["slides"]],
                    "speaker_notes": ""
                }],
                "titleandcontent": [
                    {
                        "title": slide["title"],
                        "content": slide["bullets"],
                        "speaker_notes": self._format_speaker_notes(slide.get("speaker_notes", {}))
                    } for slide in analysis_data["analysis"]["slides"]
                ],
                "ThankYou": [{
                    "title": "Thank You",
                    "content": ["Contact us for more information"],
                    "speaker_notes": ""
                }]
            }
            print("Constructed layout_content from analysis data")
    
    def _format_speaker_notes(self, notes_dict):
        """Format speaker notes dictionary into a string"""
        if not notes_dict:
            return ""
        return "\n".join([f"{key}: {value}" for key, value in notes_dict.items() if value])
    
    def load_content_from_variable(self, content_data):
        """Load content from a variable instead of a file"""
        try:
            if isinstance(content_data, str):
                try:
                    content = json.loads(content_data)
                except json.JSONDecodeError:
                    # If it's not JSON, treat as raw text
                    content = {"raw_content": content_data}
            else:
                content = content_data
            
            # First try to get layout_content directly
            self.layout_content = content.get("layout_content", {})
            
            # If not found, try to construct from analysis data
            if not self.layout_content:
                if "analysis" in content:
                    self._construct_layout_from_analysis(content)
                elif "slides" in content:  # Handle direct slides content
                    self._construct_layout_from_analysis({"analysis": content})
                else:
                    raise ValueError("Could not find valid content structure in provided data")
            
            print("Loaded content from variable")
            print(f"Content keys: {self.layout_content.keys()}")
            return self
        except Exception as e:
            print(f"Error loading content from variable: {str(e)}")
            raise
        
    def find_placeholder(self, slide, placeholder_type):
        """Find placeholder by type (title/content)"""
        try:
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                
                if placeholder_type == "title":
                    if shape.name.lower().startswith("title"):
                        return shape
                elif placeholder_type == "content":
                    if shape.name.lower().startswith("content"):
                        return shape
            
            for placeholder in slide.placeholders:
                if hasattr(placeholder, 'placeholder_format'):
                    if placeholder_type == "title" and placeholder.placeholder_format.type == 1:
                        return placeholder
                    elif placeholder_type == "content" and placeholder.placeholder_format.type == 2:
                        return placeholder
            
            return None
        except Exception as e:
            print(f"Error finding placeholder: {e}")
            return None
    
    def add_speaker_notes(self, slide, notes_text):
        """Add speaker notes to a slide"""
        try:
            if not notes_text:
                return
            
            text_frame = slide.notes_slide.notes_text_frame
            text_frame.clear()
            
            # Add the notes text
            p = text_frame.paragraphs[0]
            p.text = notes_text
            
            # Format the notes text
            for paragraph in text_frame.paragraphs:
                if paragraph.font:
                    paragraph.font.size = Pt(12)
                    paragraph.font.name = 'Calibri'
            
            print("  ✓ Added speaker notes")
        except Exception as e:
            print(f"Error adding speaker notes: {e}")
    
    
    def fill_text_placeholder(self, placeholder, content, is_title=False, is_secondary_headline=False, is_agenda=False):
        try:
            if not placeholder or not hasattr(placeholder, 'text_frame'):
                return False
            
            text_frame = placeholder.text_frame
            text_frame.clear()
            
            if isinstance(content, list):
                if content:
                    text_frame.text = content[0]
                    for item in content[1:]:
                        p = text_frame.add_paragraph()
                        p.text = item
                        p.level = 0
            else:
                text_frame.text = str(content)
            
            # Set text color based on template type
            if self.template_type == 1:
                normal_text_color = RGBColor(255, 255, 255)  # White
            else:
                normal_text_color = RGBColor(0, 0, 0)  # Black
            
            for paragraph in text_frame.paragraphs:
                if paragraph.font:
                    if is_title:
                        paragraph.font.bold = False
                        paragraph.font.size = Pt(36)
                        paragraph.font.name = 'Barlow'
                        paragraph.font.all_caps = True
                        paragraph.font.color.rgb = RGBColor(42, 92, 170)  # Blue for title (same for both)
                    elif is_secondary_headline:
                        paragraph.font.bold = True
                        paragraph.font.size = Pt(15)
                        paragraph.font.name = 'Barlow'
                        paragraph.font.all_caps = True
                        paragraph.font.color.rgb = RGBColor(42, 92, 170)  # Blue for secondary (same for both)
                    else:
                        paragraph.font.size = Pt(18)
                        paragraph.font.name = 'Barlow'
                        # Always use white for agenda content, otherwise use template-specific color
                        paragraph.font.color.rgb = RGBColor(255, 255, 255) if is_agenda else normal_text_color
            
            return True
        except Exception as e:
            print(f"Error filling text placeholder: {e}")
            return False
            
    def remove_unused_slides(self, used_slide_indices):
        if not self.presentation or not self.presentation.slides:
            return
        
        total_slides = len(self.presentation.slides)
        last_slide_index = total_slides - 1
        
        slides_to_delete = [
            i for i in range(total_slides) 
            if i not in used_slide_indices and i != last_slide_index
        ]
        
        for slide_index in sorted(slides_to_delete, reverse=True):
            try:
                xml_slides = self.presentation.slides._sldIdLst
                slides = list(xml_slides)
                xml_slides.remove(slides[slide_index])
                print(f"Removed unused slide at index {slide_index}")
            except Exception as e:
                print(f"Error removing slide {slide_index}: {e}")
    
    def fill_slides(self):
        if not self.presentation:
            self.load_template()
        
        if not self.layout_content:
            raise ValueError("Content not loaded. Call load_content() or load_content_from_variable() first.")
        
        print("\n=== FILLING TEMPLATE ===")
        used_slide_indices = []
        
        # Process TITLE slide
        if "TITLE" in self.layout_content and len(self.presentation.slides) > 0:
            title_content = self.layout_content["TITLE"][0]
            slide = self.presentation.slides[0]
            self._fill_title_slide(slide, title_content)
            used_slide_indices.append(0)
        
        # Process Agenda slide
        if "Agenda" in self.layout_content and len(self.presentation.slides) > 1:
            agenda_content = self.layout_content["Agenda"][0]
            slide = self.presentation.slides[1]
            self._fill_agenda_slide(slide, agenda_content)
            used_slide_indices.append(1)
        
        # Process titleandcontent slides
        if "titleandcontent" in self.layout_content:
            for i, content in enumerate(self.layout_content["titleandcontent"], start=2):
                if i >= len(self.presentation.slides):
                    print(f"Warning: Not enough slides for all content. Stopped at slide {i}")
                    break
                slide = self.presentation.slides[i]
                self._fill_title_content_slide(slide, content)
                used_slide_indices.append(i)
        
        # Process ThankYou slide
        if "ThankYou" in self.layout_content and self.presentation.slides:
            thank_you_content = self.layout_content["ThankYou"][0]
            last_slide = self.presentation.slides[-1]
            self._fill_thank_you_slide(last_slide, thank_you_content)
            used_slide_indices.append(len(self.presentation.slides) - 1)
        
        self.remove_unused_slides(used_slide_indices)
        self.presentation.save(self.output_path)
        print("\n=== COMPLETED ===")
        print(f"Presentation saved to: {self.output_path}")
        return True
    
    def _fill_title_slide(self, slide, content):
        print(f"\nProcessing Title Slide: {content.get('title', '')}")
        title_placeholder = self.find_placeholder(slide, "title")
        if title_placeholder and content.get("title"):
            self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
            print("  ✓ Filled title")
        
        # Add speaker notes if available
        if "speaker_notes" in content:
            self.add_speaker_notes(slide, content["speaker_notes"])
    
    def _fill_agenda_slide(self, slide, content):
        print(f"\nProcessing Agenda Slide: {content.get('title', '')}")
        title_placeholder = self.find_placeholder(slide, "title")
        content_placeholder = self.find_placeholder(slide, "content")
        
        if title_placeholder and content.get("title"):
            self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
            print("  ✓ Filled agenda title")
        
        if content_placeholder and content.get("content"):
            # Explicitly mark this as agenda content to force white color
            self.fill_text_placeholder(content_placeholder, content["content"], is_agenda=True)
            print(f"  ✓ Filled agenda content ({len(content['content'])} items)")
        
        # Add speaker notes if available
        if "speaker_notes" in content:
            self.add_speaker_notes(slide, content["speaker_notes"])
    
    def _fill_title_content_slide(self, slide, content):
        print(f"\nProcessing Content Slide: {content.get('title', '')}")
        title_placeholder = self.find_placeholder(slide, "title")
        content_placeholder = self.find_placeholder(slide, "content")
        
        if title_placeholder and content.get("title"):
            self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
            print("  ✓ Filled slide title")
        
        if content_placeholder and content.get("content"):
            is_secondary = "AREAS OF FOCUS" in content.get("content", [""])[0]
            self.fill_text_placeholder(content_placeholder, content["content"], 
                                    is_secondary_headline=is_secondary)
            print(f"  ✓ Filled slide content ({len(content['content'])} points)")
        
        # Add speaker notes if available
        if "speaker_notes" in content:
            self.add_speaker_notes(slide, content["speaker_notes"])
        
    def _fill_thank_you_slide(self, slide, content):
        print(f"\nProcessing Thank You Slide: {content.get('title', '')}")
        title_placeholder = self.find_placeholder(slide, "title")
        content_placeholder = self.find_placeholder(slide, "content")
        
        if title_placeholder and content.get("title"):
            self.fill_text_placeholder(title_placeholder, content["title"], is_title=True)
            print("  ✓ Filled thank you title")
        
        if content_placeholder and content.get("content"):
            self.fill_text_placeholder(content_placeholder, content["content"])
            print(f"  ✓ Filled contact information ({len(content['content'])} items)")
        
        # Add speaker notes if available
        if "speaker_notes" in content:
            self.add_speaker_notes(slide, content["speaker_notes"])


def main():
    # Initialize the template filler
    filler = TemplateFiller(
        template_path="template_1.pptx",
        output_path="filled_presentation.pptx"
    )
    
    # Load content from variable (or use load_content() for file)
    filler.load_content(r"C:\Users\T Manoj\Desktop\ppt_maker\backend\layout_slide_data.json")
    
    
    # Load template and fill slides
    filler.load_template().fill_slides()
    
    print("Presentation created successfully!")


if __name__ == "__main__":
    main()