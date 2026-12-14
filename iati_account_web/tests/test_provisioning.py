from unittest import mock

import libsuitecrm
from django.test import SimpleTestCase
from iati_account_web.views import __provision_create_or_link_person_in_crm as create_or_link_person
from iati_account_web.views import __provision_find_person_to_link as find_person_to_link


def person(record_id, email, identity_id=""):
    return {"id": record_id, "attributes": {"email1": email, "iati_identityservice_id": identity_id}}


def fake_crm(*people):
    crm = mock.Mock()
    crm.get_records.return_value = {"data": list(people)}
    crm.create_record.return_value = {"id": "NEW-ID"}
    return crm


def fake_request():
    request = mock.Mock()
    request.user.email = "person@example.org"
    request.user.oidc_sub = "SUB"
    return request


class FindPersonToLinkTestCase(SimpleTestCase):
    def test_finds_single_unlinked_match(self):
        crm = fake_crm(person("ID1", "person@example.org"))
        self.assertEqual(find_person_to_link(crm, fake_request()), "ID1")

    def test_ignores_case(self):
        crm = fake_crm(person("ID1", "PERSON@example.ORG"))
        self.assertEqual(find_person_to_link(crm, fake_request()), "ID1")

    def test_ignores_match_whose_email_changed(self):
        crm = fake_crm(person("ID1", "other@example.org"))
        self.assertIsNone(find_person_to_link(crm, fake_request()))

    def test_already_linked_person_is_ignored(self):
        crm = fake_crm(person("ID1", "person@example.org", "IDENTITY-ID"))
        self.assertIsNone(find_person_to_link(crm, fake_request()))

    def test_multiple_matches_are_ignored(self):
        crm = fake_crm(
            person("ID1", "person@example.org"),
            person("ID2", "person@example.org"),
        )
        self.assertIsNone(find_person_to_link(crm, fake_request()))

    def test_own_record(self):
        crm = fake_crm(person("ID1", "person@example.org", "SUB"))
        self.assertEqual(find_person_to_link(crm, fake_request()), "ID1")

    def test_own_record_among_several_matches(self):
        crm = fake_crm(
            person("ID1", "person@example.org"),
            person("ID2", "person@example.org"),
            person("ID3", "person@example.org", "SUB"),
        )
        self.assertEqual(find_person_to_link(crm, fake_request()), "ID3")


class CreateOrLinkPersonTestCase(SimpleTestCase):
    @mock.patch("iati_account_web.views.SuiteCRM")
    def test_links_instead_of_creating(self, crm_class):
        crm_class.return_value = fake_crm(person("ID1", "person@example.org"))
        request = fake_request()
        self.assertTrue(create_or_link_person(request))
        self.assertEqual(request.user.registry_id, "ID1")
        crm_class.return_value.create_record.assert_not_called()
        crm_class.return_value.update_record.assert_called_once_with(
            "Contacts", "ID1", {"iati_identityservice_id": "SUB"}
        )

    @mock.patch("iati_account_web.views.SuiteCRM")
    def test_creates_if_no_match(self, crm_class):
        crm_class.return_value = fake_crm()
        request = fake_request()
        self.assertTrue(create_or_link_person(request))
        self.assertEqual(request.user.registry_id, "NEW-ID")
        crm_class.return_value.update_record.assert_not_called()

    @mock.patch("iati_account_web.views.SuiteCRM")
    def test_fails_if_search_fails(self, crm_class):
        crm = fake_crm()
        crm.get_records.side_effect = libsuitecrm.RequestFailed(500, "Server Error", "msg", "detail")
        crm_class.return_value = crm
        self.assertFalse(create_or_link_person(fake_request()))
        crm.create_record.assert_not_called()

    @mock.patch("iati_account_web.views.SuiteCRM")
    def test_fails_if_link_fails(self, crm_class):
        crm = fake_crm(person("ID1", "person@example.org"))
        crm.update_record.side_effect = libsuitecrm.RequestFailed(500, "Server Error", "msg", "detail")
        crm_class.return_value = crm
        self.assertFalse(create_or_link_person(fake_request()))
        crm.create_record.assert_not_called()
