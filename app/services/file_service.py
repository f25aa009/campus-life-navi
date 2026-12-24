"""
ファイルアップロード処理
"""
import os
import imghdr
from config import Config

class FileService:
    """ファイルアップロードに関するビジネスロジック"""

    # 許可する画像形式と、対応する拡張子
    IMAGE_FORMATS = {
        'jpeg': ('.jpg', '.jpeg'),
        'png': ('.png',),
        'gif': ('.gif',),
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
        file_data = file.read()
        file.seek(0)  # 後で保存するため先頭に戻す
        file_type = imghdr.what(None, file_data)

        if file_type not in self.IMAGE_FORMATS:
            return '画像ファイルではありません'

        # 拡張子と実際の形式が一致するかチェック
        if file_ext not in self.IMAGE_FORMATS[file_type]:
            return 'ファイルの拡張子と内容が一致していません'

        return None

    def save_review_photo(self, file, review_id):
        """口コミ写真を保存"""
        file_ext = os.path.splitext(file.filename)[1].lower()
        filename = f'review_{review_id}{file_ext}'

        # 保存先ディレクトリの確認（存在しなければ作成）
        upload_dir = Config.UPLOAD_FOLDER
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir, exist_ok=True)

        # ファイル保存
        file_path = os.path.join(upload_dir, filename)
        file.save(file_path)

        return filename

    def delete_review_photo(self, filename):
        """口コミ写真を削除"""
        if not filename:
            return True

        file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                return True
            except Exception as e:
                print(f"ファイル削除エラー: {e}")
                return False

        return True