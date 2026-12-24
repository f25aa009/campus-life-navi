"""
ファイルアップロード処理
"""
import os
from PIL import Image
from config import Config

class FileService:
    """ファイルアップロードに関するビジネスロジック"""

    # 許可する画像形式と、対応する拡張子
    IMAGE_FORMATS = {
        'JPEG': ('.jpg', '.jpeg'),
        'MPO': ('.jpg', '.jpeg'),  # 一部のスマホ・カメラが作るJPEG
        'PNG': ('.png',),
        'GIF': ('.gif',),
    }

    def validate_image(self, file):
        """画像ファイルのバリデーション"""
        if not file or not file.filename:
            return None

        # 拡張子チェック
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in Config.ALLOWED_EXTENSIONS:
            return 'jpg, jpeg, png, gifのみ対応しています'

        # ファイルサイズチェック
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > Config.MAX_CONTENT_LENGTH:
            return '画像ファイルは5MB以下にしてください'

        # ファイル内容のチェック（拡張子偽装対策）
        try:
            img = Image.open(file)
            img.verify()
            actual_format = img.format
        except Exception:
            return '画像ファイルではありません'
        finally:
            file.seek(0)  # 後で保存するため先頭に戻す

        if actual_format not in self.IMAGE_FORMATS:
            return '対応していない画像形式です'

        # 拡張子と実際の形式が一致するかチェック
        if file_ext not in self.IMAGE_FORMATS[actual_format]:
            return 'ファイルの拡張子と内容が一致していません'

        return None
