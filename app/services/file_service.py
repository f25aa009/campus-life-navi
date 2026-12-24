"""
ファイルアップロード処理
"""
import os
from config import Config

class FileService:
    """ファイルアップロードに関するビジネスロジック"""

    # マジックナンバー（ファイルの先頭バイト）と、対応する拡張子
    IMAGE_SIGNATURES = (
        (b'\xff\xd8\xff', ('.jpg', '.jpeg')),    # JPEG
        (b'\x89PNG\r\n\x1a\n', ('.png',)),       # PNG
        (b'GIF87a', ('.gif',)),                  # GIF
        (b'GIF89a', ('.gif',)),                  # GIF
    )

    def _detect_image_extensions(self, file):
        """ファイルの内容から画像形式を判定し、対応する拡張子を返す（画像でなければNone）"""
        file.seek(0)
        header = file.read(8)
        file.seek(0)  # 後で保存するため先頭に戻す

        for signature, extensions in self.IMAGE_SIGNATURES:
            if header.startswith(signature):
                return extensions
        return None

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
        actual_extensions = self._detect_image_extensions(file)
        if actual_extensions is None:
            return '画像ファイルではありません'

        # 拡張子と実際の形式が一致するかチェック
        if file_ext not in actual_extensions:
            return 'ファイルの拡張子と内容が一致していません'

        return None

    # save_review_photo / delete_review_photo は変更なし