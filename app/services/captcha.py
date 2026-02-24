import requests
from flask import current_app

def verify_captcha(token: str) -> bool:
    """Verify hCaptcha token with hCaptcha API"""
    secret = current_app.config['HCAPTCHA_SECRET_KEY']

    # Test secret key — always passes on localhost
    if secret == '0x0000000000000000000000000000000000000000':
        return True

    response = requests.post('https://hcaptcha.com/siteverify', data={
        'secret': secret,
        'response': token
    })

    result = response.json()
    return result.get('success', False)