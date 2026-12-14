# De-Wonders Tech website (Django)

## Run it
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser                      # this is your admin login
python manage.py seed_demo                            # optional: sample blog posts
python manage.py runserver
```
- Website: http://127.0.0.1:8000/
- Admin login: http://127.0.0.1:8000/panel/login/  (sign in with username **or** email)
- Built-in Django admin (fallback): http://127.0.0.1:8000/django-admin/

## Set your real contact details
Edit the bottom of `config/settings.py`, or set env vars `SITE_WHATSAPP` (digits only, e.g. 2348012345678),
`SITE_EMAIL`, `SITE_PHONE`, `SITE_LOCATION`. They update the WhatsApp bubble, contact page and footer everywhere.

## Layout
```
assets/            css/ js/ img/ (served at /static/ — put fonts, jQuery, Bootstrap here too)
templates/         base.html, core/ (home, about, contact), blog/, panel/ (admin dashboard)
core/              home/about/contact pages, Enquiry + MediaUpload models
blog/              Post + Category models, blog list/detail
panel/             custom staff-only dashboard: posts, categories, uploads, enquiries
```
Run tests: `python manage.py test`

## Before going live
Set `DJANGO_DEBUG=0`, a real `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, run `collectstatic`,
and serve `/media/` and `/static/` from your web server.
