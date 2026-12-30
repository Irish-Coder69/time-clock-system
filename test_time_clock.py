import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from time_clock import TimeClock
from time_clock_gui import TimeClockData


class PayrollTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = str(Path(directory.name) / 'payroll.json')
        self.manager = TimeClockData(self.path)
        self.manager.add_employee('A', 'A', '', 'Test', 20, 30)

    def test_inclusive_pay_dates_and_weekly_overtime(self):
        monday = datetime(2026, 12, 21, 8)
        for offset in range(5):
            start = monday + timedelta(days=offset)
            self.manager.add_manual_entry('A', start, start + timedelta(hours=8 + (offset == 4)))
        friday = datetime(2026, 12, 25)
        self.manager.add_holiday_hours('A', friday, 4)
        work, holiday = self.manager.get_payroll_report(friday, friday)
        self.assertEqual((work['gross_pay'], work['overtime_hours']), (190, 1))
        self.assertEqual((holiday['gross_pay'], holiday['overtime_hours']), (80, 0))

    def test_approval_rechecks_available_balance(self):
        self.manager.adjust_pto_balance('A', 'PTO', 8)
        for hours in (6, 6):
            self.assertTrue(self.manager.request_leave('A', 'PTO', '12/25/2026', '12/25/2026', hours)[0])
        self.assertTrue(self.manager.approve_leave_request(1, 'Test')[0])
        self.assertFalse(self.manager.approve_leave_request(2, 'Test')[0])
        stored = TimeClockData(self.path)
        self.assertEqual(stored.get_employee('A')['pto_balance'], 2)
        self.assertEqual(stored.data['leave_requests'][1]['status'], 'Pending')

    def test_delete_history_preserves_other_open_shift(self):
        self.manager.clock_in('A')
        self.manager.clock_out('A')
        self.manager.add_employee('B', 'B', '', 'Test', 20, 30)
        self.manager.clock_in('B')
        self.manager.start_break('B')
        self.assertTrue(self.manager.delete_employee_with_entries('A')[0])
        cli = TimeClock(self.path)
        self.assertFalse(cli.clock_out('B'))
        self.assertTrue(cli.end_break('B')[0])
        self.assertTrue(cli.clock_out('B'))
        entry, = TimeClockData(self.path).get_time_entries()
        self.assertEqual(entry['employee_id'], 'B')
        self.assertEqual(len(entry['breaks']), 1)

    def test_failed_save_preserves_previous_file(self):
        path = Path(self.path)
        original = path.read_bytes()
        for model in (TimeClock, TimeClockData):
            manager = model(self.path)
            manager.data['invalid'] = object()
            with self.assertRaises(TypeError):
                manager.save_data()
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(path.parent.iterdir()), [path])