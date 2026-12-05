import unittest

from edge_oracle.extract import extract, extract_fields, extract_primary_action, extract_states
from edge_oracle.models import Story
from helpers import CHECKOUT


class ExtractTests(unittest.TestCase):
    def test_actor_and_action_from_story_template(self):
        model = extract(Story(text=CHECKOUT, title="Checkout"))
        self.assertEqual(model.actors, ["shopper"])
        self.assertEqual((model.action, model.object), ("apply", "coupon code"))

    def test_field_types_are_inferred(self):
        fields = {f.name: f.type for f in extract_fields("Enter your email address, phone number, date of birth, upload an avatar and set the quantity.")}
        self.assertEqual(fields["email address"], "email")
        self.assertEqual(fields["phone number"], "phone")
        self.assertEqual(fields["date of birth"], "date")
        self.assertEqual(fields["avatar"], "file")
        self.assertEqual(fields["quantity"], "quantity")

    def test_limits_from_story_sentence(self):
        fields = {f.name: f for f in extract_fields("The coupon code is up to 20 characters. Upload a CSV file (maximum 10 MB).")}
        self.assertEqual(fields["coupon code"].limits["max_length"], 20)
        self.assertEqual(fields["csv file"].limits["max_size_mb"], 10)

    def test_confirmation_email_is_not_a_field(self):
        names = [f.name for f in extract_fields("The shopper receives a confirmation email.")]
        self.assertNotIn("email", names)

    def test_states_detected_and_normalised(self):
        self.assertEqual(extract_states("Orders can be pending, paid or canceled."), ["pending", "paid", "cancelled"])

    def test_roles_include_actor_and_mentions(self):
        model = extract(Story(text="As a workspace admin I want to invite a viewer or an editor."))
        self.assertEqual(model.roles[0], "workspace admin")
        self.assertIn("viewer", model.roles)
        self.assertIn("editor", model.roles)

    def test_primary_action_fallback(self):
        self.assertEqual(extract_primary_action("Nothing actionable here."), ("complete", "item"))

    def test_deterministic(self):
        a = extract(Story(text=CHECKOUT))
        b = extract(Story(text=CHECKOUT))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
