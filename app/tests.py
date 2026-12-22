from io import BytesIO
from pathlib import Path
import shutil
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .models import UserProfile


class ProfileAuthenticationTests(TestCase):
    def test_anonymous_profile_request_redirects_to_project_login(self):
        response = self.client.get('/profile/')

        self.assertRedirects(response, '/login/?next=/profile/')

    def test_login_returns_user_to_requested_profile(self):
        user = User.objects.create_user(
            username='profile-user',
            password='S0methingVerySecure!35',
        )
        UserProfile.objects.create(
            user=user,
            gender='Other',
            phone_number='1234567890',
            address='Test address',
        )

        response = self.client.post(
            '/login/?next=/profile/',
            {
                'username': 'profile-user',
                'password': 'S0methingVerySecure!35',
                'next': '/profile/',
            },
        )

        self.assertRedirects(response, '/profile/')

    def test_login_without_next_redirects_to_profile(self):
        user = User.objects.create_user(
            username='profile-user',
            password='S0methingVerySecure!35',
        )
        UserProfile.objects.create(
            user=user,
            gender='Other',
            phone_number='1234567890',
            address='Test address',
        )

        response = self.client.post(
            '/login/',
            {
                'username': 'profile-user',
                'password': 'S0methingVerySecure!35',
            },
        )

        self.assertRedirects(response, '/profile/')

    def test_invalid_login_displays_error(self):
        response = self.client.post(
            '/login/',
            {'username': 'unknown-user', 'password': 'incorrect'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct username and password')

    def test_existing_user_without_profile_can_open_profile_page(self):
        user = User.objects.create_user(
            username='legacy-user',
            password='S0methingVerySecure!35',
        )
        self.client.force_login(user)

        response = self.client.get('/profile/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Not provided')


class RegistrationProfileTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(shutil.rmtree, self.media_dir, ignore_errors=True)

    def test_registration_saves_image_and_profile_details(self):
        image_buffer = BytesIO()
        Image.new('RGB', (1, 1), color='white').save(image_buffer, format='PNG')
        image = SimpleUploadedFile(
            'portrait.png',
            image_buffer.getvalue(),
            content_type='image/png',
        )

        response = self.client.post(
            '/register/',
            {
                'username': 'profile-user',
                'first_name': 'Profile',
                'last_name': 'User',
                'email': 'profile@example.com',
                'password1': 'S0methingVerySecure!35',
                'password2': 'S0methingVerySecure!35',
                'age': '30',
                'gender': 'Other',
                'phone_number': '1234567890',
                'address': 'Test address',
                'bio': 'Test bio',
                'profile_picture': image,
            },
        )

        self.assertRedirects(response, '/')
        user = User.objects.get(username='profile-user')
        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.age, 30)
        self.assertEqual(profile.profile_picture.name, 'images/portrait.png')

        response = self.client.get('/profile/')
        self.assertContains(response, 'Profile User')
        self.assertContains(response, 'profile@example.com')
        self.assertContains(response, 'Test address')
        self.assertContains(response, profile.profile_picture.url)
        self.assertTrue(Path(self.media_dir, profile.profile_picture.name).is_file())
