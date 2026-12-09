// days of month m (0-11) of year y that an event touches; all-day end dates are exclusive
// shortcut: uses the visitor's time zone, so late events can land a day off abroad; use Europe/Dublin if that matters
function busyDays(items, y, m) {
    const at = t => t.dateTime ? new Date(t.dateTime) : new Date(t.date + 'T00:00');
    const busy = new Set();
    for (const ev of items) {
        const start = at(ev.start), last = Math.max(start, at(ev.end) - 1);
        for (const d = new Date(start.getFullYear(), start.getMonth(), start.getDate()); d <= last; d.setDate(d.getDate() + 1))
            if (d.getFullYear() === y && d.getMonth() === m) busy.add(d.getDate());
    }
    return busy;
}
if (typeof module !== 'undefined') module.exports = busyDays; // for node --test
