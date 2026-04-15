import os

class FileManager:
    @staticmethod
    def read_file(file_path):
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        return None

    @staticmethod
    def write_file(file_path, content):
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
