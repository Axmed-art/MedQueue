(() => {
  const allowedEvents = new Set(['clinic_view', 'booking_start']);

  window.medqueueTrack = (eventType, clinicName = '') => {
    if (!allowedEvents.has(eventType)) return;
    const payload = { event_type: eventType };
    if (typeof clinicName === 'string' && clinicName.trim()) {
      payload.clinic_name = clinicName.trim().slice(0, 160);
    }
    fetch('/api/analytics/events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      keepalive: true,
    }).catch(() => {});
  };
})();
