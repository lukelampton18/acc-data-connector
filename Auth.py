# Welcome to your new notebook
# Type here in the cell editor to add code!
import requests as rq
import jwt
import time

from zoneinfo import ZoneInfo
from requests_oauthlib import OAuth2Session
from base64 import b64encode

from DB_Actions import *
from constants import *

class Authentication():
    def __init__(self):
        self.db = Db_Actions()

    def get_acc_access_token(self, company, token_type='two'):
        if company not in ['awc', 'leo']:
            raise SystemExit("invalid company code. Required to be one of 'awc' or 'leo'")

        creds = ACC_CLIENT_ID + ':' + ACC_CLIENT_SECRET
        b64creds = b64encode(creds.encode('utf-8')).decode('utf-8')

        url = 'https://developer.api.autodesk.com/authentication/v2/token'

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'Authorization': f'Basic {b64creds}'
        }

        if token_type == 'two':
            data = {
                'grant_type': 'client_credentials',
                'scope': ['data:read', 'account:read', 'user-profile:read']
            }
            res = rq.post(url, headers=headers, data=data)
            return res.json()['access_token']
        else:
            cached_token = self.db.fetch_access_token_from_fabric(company)

            payload = jwt.decode(cached_token['access_token'], options={"verify_signature": False})
            token_expiration = payload['exp']

            # check the expiration on the token and continue use if valid for another 10+ minutes
            if token_expiration > time.time() - 600:
                return cached_token['access_token']
            
            refresh_token = cached_token['refresh_token']

            # if token is expired, issue a new one
            data = {
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token,
                'scope': ['data:read', 'account:read', 'user-profile:read']
            }

            res_json = None 

            try:
                res = rq.post(url, headers=headers, data=data)
            except Exception as e:
                print(e)

            res_json = res.json()

            # write the new token back to cache in fabric
            self.db.write_new_access_token(res_json, company)

            return res_json['access_token'] 
            
    def get_acc_three_legged_access_token(self, company):
        if company not in ['awc', 'leo']:
            raise SystemExit("invalid company code. Required to be one of 'awc' or 'leo'")

        url = f'{BASE_URL}/authentication/v2/authorize'
        oauth = OAuth2Session(ACC_CLIENT_ID, redirect_uri=REDIRECT_URI, scope=SCOPE)
        authorization_url, state = oauth.authorization_url(url)

        print(authorization_url)

        token_url = f'{BASE_URL}/authentication/v2/token'

        authorization_response = input("Paste full redirect URL here: ") 
        token = oauth.fetch_token(token_url=token_url, authorization_response=authorization_response, client_secret=ACC_CLIENT_SECRET)

        self.db.write_new_access_token(token, company)