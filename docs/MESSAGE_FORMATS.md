# Public message formats

## Electricity schedule

Initial post:

```text
💡 Графіки світла на сьогодні, DD.MM.YYYY:

3.2:
\tHH:MM—HH:MM
\tN годин без світла

5.1:
\tHH:MM—HH:MM
\tN годин без світла

ℹ️ Графік може змінюватися протягом дня.
Джерело: ДТЕК Одеські електромережі
```

For every confirmed schedule change, publish a NEW message beginning with `💡 Оновлені графіки світла`. Never edit or delete the previous post. Do not publish a guessed or stale schedule.

## Manual posts

Manual posts are sent only by authorized administrators and must not be presented as verified official alert or DTEK notices unless their source and status have been independently verified.