from django.test import TestCase


class UnavailableTestCase(TestCase):
    MESSAGE = "IATI Account is temporarily unavailable"

    def test_home_page_shows_message_without_sign_in_links(self):
        response = self.client.get("/en/")
        self.assertContains(response, self.MESSAGE)
        self.assertNotContains(response, "/identity/oidc/authenticate/")

    def test_sign_in_pages_show_message(self):
        for url in ("/identity/oidc/authenticate/", "/identity/oidc/callback/?code=abc&state=xyz"):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), self.MESSAGE, status_code=503)

    def test_direct_links_show_message(self):
        for url in ("/en/data/", "/en/account/", "/identity/provisioning"):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url, follow=True), self.MESSAGE, status_code=503)
