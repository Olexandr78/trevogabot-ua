from datetime import date, datetime
from typing import Iterable


def parse_interval(value: str) -> tuple[int, int]:
    """Parse HH:MM-HH:MM or HH:MM—HH:MM into minutes since midnight."""
    normalized = value.replace('—', '-').replace('–', '-').replace(' ', '')
    start_s, end_s = normalized.split('-', 1)
    def to_minutes(raw: str) -> int:
        hour_s, minute_s = raw.split(':', 1)
        hour, minute = int(hour_s), int(minute_s)
        if not (0 <= hour <= 24 and 0 <= minute < 60) or (hour == 24 and minute != 0):
            raise ValueError(f'Invalid time: {raw}')
        return hour * 60 + minute
    start, end = to_minutes(start_s), to_minutes(end_s)
    if end < start:
        end += 24 * 60
    if end == start:
        raise ValueError('An interval cannot have zero duration')
    return start, end


def total_outage_minutes(intervals: Iterable[str]) -> int:
    total = 0
    for interval in intervals:
        start, end = parse_interval(interval)
        total += end - start
    return total


def ukrainian_duration(minutes: int) -> str:
    hours, mins = divmod(minutes, 60)
    if mins == 0:
        return f'{hours} годин без світла'
    return f'{hours} год {mins} хв без світла'


def format_schedule(schedule_date: date, queues: dict[str, list[str]], updated: bool = False) -> str:
    prefix = '💡 Оновлені графіки світла' if updated else '💡 Графіки світла'
    lines = [f'{prefix} на сьогодні, {schedule_date:%d.%m.%Y}:']
    for queue in ('3.2', '5.1'):
        intervals = queues.get(queue)
        lines.append('')
        lines.append(f'{queue}:')
        if intervals is None:
            lines.append('Графік ще не опубліковано')
        elif not intervals:
            lines.append('Без відключень')
        else:
            lines.extend(f'\t{item}' for item in intervals)
            lines.append(f'\t{ukrainian_duration(total_outage_minutes(intervals))}')
    lines.extend(['', 'ℹ️ Графік може змінюватися протягом дня.', 'Джерело: ДТЕК Одеські електромережі'])
    return '\n'.join(lines)
