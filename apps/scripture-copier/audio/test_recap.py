"""Guard the spoken daily opening independently of the generated audio catalog."""
import unittest

from render import APP, YEAR, intro_text, material, read, weekly_reading


class RecapTests(unittest.TestCase):
    def test_first_monday(self):
        date, _, announcement, _ = next(material(1))
        self.assertEqual(intro_text(1, date, "", announcement),
                         "Today is Monday, December 28th, 2026. "
                         "This week covers Matthew chapter 1 and Luke chapter 1.\n\n"
                         "Today we will read Matthew, chapter 1, verses 1 through 15.")
        with self.assertRaises(ValueError):
            intro_text(1, date, "Listen for something.", announcement)

    def test_new_year(self):
        date, _, announcement, _ = list(material(1))[4]
        with self.assertRaises(ValueError):
            intro_text(1, date, " ", announcement)
        self.assertEqual(intro_text(1, date, "Yesterday.", announcement),
                         "Today is Friday, January 1st, 2027. "
                         "This week covers Matthew chapter 1 and Luke chapter 1.\n\n"
                         "Yesterday.\n\nToday we will read Luke, chapter 1, verses 36 through 50.")

    def test_weekly_references(self):
        weeks = read(APP / f"cfm-schedule-{YEAR}.json")
        self.assertEqual(weekly_reading(weeks[4]), "Matthew chapter 4 and Luke chapters 4 through 5")
        self.assertEqual(weekly_reading(weeks[12]), "the assigned readings for Easter Week")
        self.assertEqual(weekly_reading(weeks[33]), "First Corinthians chapters 1 through 7")
        self.assertEqual(weekly_reading(weeks[51]), "the assigned readings for Christmas")


if __name__ == "__main__":
    unittest.main()
