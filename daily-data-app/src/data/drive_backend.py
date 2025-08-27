import os
import io
import json
import pandas as pd
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload

SCOPES = ['https://www.googleapis.com/auth/drive']

class DriveBackend:
    def __init__(self, credentials_path='credentials.json', token_path='token.json'):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.creds = None
        self.service = None
        self.daily_app_folder_id = None
        self.factures_folder_id = None
        self.authenticate()
        self.build_service()

    def authenticate(self):
        # Carrega credencials desades si existeixen
        if os.path.exists(self.token_path):
            with open(self.token_path, 'r') as f:
                data = json.load(f)
            self.creds = Credentials.from_authorized_user_info(data, SCOPES)
        else:
            if not os.path.exists(self.credentials_path):
                raise FileNotFoundError(f"No s'ha trobat {self.credentials_path}. Col·loca el fitxer de credencials OAuth 2.0 al projecte.")
            flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
            # Obre un servidor local per obtenir el codi d'autorització
            creds = flow.run_local_server(port=0)
            self.creds = creds
            # Desa el token per ús futur
            with open(self.token_path, 'w') as f:
                f.write(self.creds.to_json())

    def build_service(self):
        self.service = build('drive', 'v3', credentials=self.creds)

    def find_folder(self, name, parent_id=None):
        q = f"mimeType='application/vnd.google-apps.folder' and name='{name}' and trashed=false"
        if parent_id:
            q += f" and '{parent_id}' in parents"
        res = self.service.files().list(q=q, spaces='drive', fields='files(id, name)').execute()
        files = res.get('files', [])
        return files[0] if files else None

    def create_folder(self, name, parent_id=None):
        body = {'name': name, 'mimeType': 'application/vnd.google-apps.folder'}
        if parent_id:
            body['parents'] = [parent_id]
        created = self.service.files().create(body=body, fields='id, name').execute()
        return created

    def ensure_structure(self):
        # Assegura l'existència de Daily_App i Factures_Tractades
        daily = self.find_folder('Daily_App')
        if not daily:
            daily = self.create_folder('Daily_App')
        self.daily_app_folder_id = daily['id']

        factures = self.find_folder('Factures_Tractades', parent_id=self.daily_app_folder_id)
        if not factures:
            factures = self.create_folder('Factures_Tractades', parent_id=self.daily_app_folder_id)
        self.factures_folder_id = factures['id']

    def get_registro_file(self):
        # Cerca un fitxer CSV anomenat Registro_usuario.csv dins Daily_App
        q = f"name='Registro_usuario.csv' and trashed=false and '{self.daily_app_folder_id}' in parents"
        res = self.service.files().list(q=q, spaces='drive', fields='files(id, name, mimeType)').execute()
        files = res.get('files', [])
        return files[0] if files else None

    def download_csv_to_df(self, file_id):
        request = self.service.files().get_media(fileId=file_id)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        fh.seek(0)
        return pd.read_csv(fh)

    def upload_df(self, df: pd.DataFrame, name: str, parent_id: str = None):
        csv_bytes = df.to_csv(index=False).encode('utf-8')
        fh = io.BytesIO(csv_bytes)
        media = MediaIoBaseUpload(fh, mimetype='text/csv', resumable=True)
        # Cerca si ja existeix
        existing = self.get_registro_file()
        if existing:
            # Actualitza el fitxer existent
            updated = self.service.files().update(fileId=existing['id'], media_body=media, fields='id, name').execute()
            return updated
        else:
            body = {'name': name}
            if parent_id:
                body['parents'] = [parent_id]
            created = self.service.files().create(body=body, media_body=media, fields='id, name').execute()
            return created

    def upload_file_bytes(self, bytes_io, name: str, parent_id: str = None, mimetype='application/octet-stream'):
        media = MediaIoBaseUpload(bytes_io, mimetype=mimetype, resumable=True)
        body = {'name': name}
        if parent_id:
            body['parents'] = [parent_id]
        created = self.service.files().create(body=body, media_body=media, fields='id, name').execute()
        return created
