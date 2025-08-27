from fastapi import UploadFile
# from sqladmin.widgets import select, input
from utility.aws import upload_user_image

class ImageUploadInput(input.FileInput):
    async def parse_form_data(self, request, data):
        file: UploadFile = data.get(self.name)
        if file and file.filename:
            user_id = request.state.identity.id 
            url = await upload_user_image(user_id, file)
            return url
        return None
