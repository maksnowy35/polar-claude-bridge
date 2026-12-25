import unittest

from healthctx.journal import journal_by_day


def entry(entry_type, value="", time="20:00", item=""):
    return {"date": "2026-12-01", "time": time, "type": entry_type, "item": item, "value": value}


class JournalByDayTest(unittest.TestCase):
    def test_alcohol_counts(self):
        self.assertEqual(journal_by_day([entry("alcohol", "0")])["2026-12-01"]["alc"], 0)
        self.assertEqual(journal_by_day([entry("alcohol")])["2026-12-01"]["alc"], 1)
        self.assertEqual(journal_by_day([entry("alcohol", "1,5"), entry("alcohol", "2")])["2026-12-01"]["alc"], 3.5)

    def test_mood_is_averaged_and_latest_caffeine_kept(self):
        day = journal_by_day([entry("mood", "4", "08:00"), entry("mood", "7", "20:00"),
                              entry("caffeine", "80", "09:30"), entry("caffeine", "80", "15:10")])["2026-12-01"]

        self.assertEqual(day["mood"], 5.5)
        self.assertEqual(day["caf_last"], "15:10")


if __name__ == "__main__":
    unittest.main()
