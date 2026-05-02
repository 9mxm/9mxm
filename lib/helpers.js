const db = require('./db');

const DAY_LABELS = {
  sat_mon_wed: 'السبت / الاثنين / الأربعاء',
  sun_tue_thu: 'الأحد / الثلاثاء / الخميس',
  fri: 'الجمعة',
  sat_special: 'السبت (مواعيد خاصة)'
};

const GENDER_LABELS = {
  male: 'ذكور',
  female: 'إناث',
  mixed: 'مختلط'
};

function formatTime(t) {
  if (!t) return '';
  const [h, m] = t.split(':').map(Number);
  const period = h >= 12 ? 'م' : 'ص';
  const h12 = h % 12 || 12;
  return `${h12}:${String(m).padStart(2, '0')} ${period}`;
}

function generateReference() {
  const date = new Date();
  const y = date.getFullYear().toString().slice(-2);
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const rand = Math.floor(Math.random() * 9000 + 1000);
  return `F1-${y}${m}-${rand}`;
}

function getSetting(key, defaultValue = '') {
  const row = db.prepare('SELECT value FROM settings WHERE key = ?').get(key);
  return row ? row.value : defaultValue;
}

function getAllSettings() {
  const rows = db.prepare('SELECT key, value FROM settings').all();
  const out = {};
  for (const r of rows) out[r.key] = r.value;
  return out;
}

function slotCapacityInfo(slotId) {
  const taken = db.prepare(`
    SELECT COUNT(*) AS cnt FROM registrations
    WHERE slot_id = ? AND status IN ('paid', 'active', 'awaiting_payment', 'pending')
  `).get(slotId).cnt;
  const slot = db.prepare('SELECT capacity FROM schedule_slots WHERE id = ?').get(slotId);
  return {
    taken,
    capacity: slot ? slot.capacity : 0,
    remaining: slot ? Math.max(0, slot.capacity - taken) : 0
  };
}

function statusLabel(status) {
  return {
    pending: 'قيد المراجعة',
    awaiting_payment: 'بانتظار الدفع',
    paid: 'مدفوع',
    active: 'نشط',
    expired: 'منتهي',
    cancelled: 'ملغي'
  }[status] || status;
}

function statusColor(status) {
  return {
    pending: 'bg-amber-100 text-amber-800 border-amber-300',
    awaiting_payment: 'bg-orange-100 text-orange-800 border-orange-300',
    paid: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    active: 'bg-blue-100 text-blue-800 border-blue-300',
    expired: 'bg-gray-100 text-gray-700 border-gray-300',
    cancelled: 'bg-red-100 text-red-800 border-red-300'
  }[status] || 'bg-gray-100 text-gray-700';
}

module.exports = {
  DAY_LABELS,
  GENDER_LABELS,
  formatTime,
  generateReference,
  getSetting,
  getAllSettings,
  slotCapacityInfo,
  statusLabel,
  statusColor
};
