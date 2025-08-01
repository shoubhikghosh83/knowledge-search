import os
import time
import uuid
from app.config import Config
from app.db_connector import DBConnector
from app.model.ppt_file import PPTFile
from app.slide_processor import SlideProcessor


class FileListener:
    def __init__(self, watch_path=None, extension=None):
        self.watch_path = watch_path or Config.WATCH_PATH
        self.extension = extension or Config.PPT_EXTENSION
        self.seen_files = set()

    def sync(self, poll_interval=5):
        print(f"Listening for PPT files in: {self.watch_path}")
        db = DBConnector()
        base_generated_path = Config.GENERATED_PATH
        while True:
            ppt_files = [f for f in os.listdir(self.watch_path) if f.endswith(self.extension)]
            new_files = set(ppt_files) - self.seen_files
            for file in new_files:
                ppt_id = str(uuid.uuid4())  # Full UUID as string
                ppt_name = file  # Full file name
                ppt_file = PPTFile(ppt_id=ppt_id, ppt_name=ppt_name)
                db.insert_ppt_file(ppt_file)
                print(f"New PPT file detected and saved: {file}, ID: {ppt_id}")
                # Create a folder named after the PPT file (without extension) in the generated path
                folder_name = os.path.splitext(ppt_name)[0]
                folder_path = os.path.join(base_generated_path, folder_name)
                os.makedirs(folder_path, exist_ok=True)
                print(f"Created folder: {folder_path}")
                # with open(os.path.join(self.watch_path, file), "rb") as ppt_file_obj:
                slides_list = SlideProcessor.extract_and_save_slides(os.path.join(self.watch_path, file), ppt_id)
                db.insert_ppt_slides(slides_list)
                self.seen_files.update(new_files)
            time.sleep(poll_interval)
