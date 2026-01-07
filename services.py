from django.core.mail import send_mail


def send_message_to_email(email, inviter_email, code, token):
    url = f"http://127.0.0.1:8000/home/verify/?token={token}"
    email_object = "Siz yangi ish oynasiga qo'shildingiz"
    email_body = (f"Sizni {inviter_email} foydalanuvchi taklif qildi"
                  f"Tasdiqlash uchun havola usriga bosing {url}"
                  f"va tasdiqlash kodini kiriting {code}")
    send_mail(
        email_object, email_body, inviter_email, [email]
    )