import os
from spire.presentation import *
from pathlib import Path
import tempfile
import shutil
from app.config import Config
from app.model.ppt_slides import PptSlides
from app.slide_summarization import SlideSummarization


class SlideProcessor:
    @staticmethod
    def extract_and_save_slides(ppt_file_obj, ppt_id):
        ppt_name = Path(ppt_file_obj).stem
        slides_dir = Path(Config.GENERATED_PATH) / ppt_name / "slides"
        images_dir = Path(Config.GENERATED_PATH) / ppt_name / "images"
        slides_dir.mkdir(parents=True, exist_ok=True)
        images_dir.mkdir(parents=True, exist_ok=False)
        print(f"Saving slides as PPTX files to: {slides_dir}")

        presentation = Presentation()
        presentation.LoadFromFile(ppt_file_obj)

        slides_list = []
        for i in range(presentation.Slides.Count):
            # Create new presentation
            new_ppt = Presentation()
            image = presentation.Slides[i].SaveAsImage()
            slide_image_path = images_dir / f"slide_{i + 1}.png"
            image.Save(str(slide_image_path))
            print(f"Saved: {slide_image_path}")
            # Import the i-th slide
            new_ppt.Slides.RemoveAt(0)  # Remove the default slide
            new_ppt.Slides.AppendBySlide(presentation.Slides[i])

            output_file = slides_dir / f"slide_{i + 1}.pptx"
            new_ppt.SaveToFile(str(output_file), FileFormat.Pptx2019)
            print(f"Saved: {output_file}")
            slide_summary = SlideSummarization().summarize_slide_image(str(slide_image_path))
            print(f"Slide {i + 1} summary: {slide_summary}")

            # Fetch summary and keywords
            summary = slide_summary.get("summary", "")
            keywords = slide_summary.get("keywords", [])
            keywords_str = ", ".join(keywords) if isinstance(keywords, list) else str(keywords)

            title = slide_summary.get("title", f"Slide {i + 1}")
            slide_sentence = (i + 1)
            pptslide = PptSlides(
                ppt_id=ppt_id,  # ppt_id to be set by caller or DB if needed
                slide_id=ppt_id+"_"+str(slide_sentence),
                slide_title=title,
                image_path=str(slide_image_path),
                slide_path=str(output_file),
                slide_summary=summary,
                slide_metadata=keywords_str
            )
            slides_list.append(pptslide)
        return slides_list
