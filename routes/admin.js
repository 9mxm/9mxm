const express = require('express');
const bcrypt = require('bcryptjs');
const db = require('../lib/db');
const { slotCapacityInfo } = require('../lib/helpers');

const router = express.Router();

// ميدلوير - يتطلب تسجيل دخول
function requireAuth(req, res, next) {
  if (!req.session.admin) return res.redirect('/admin/login');
  next();
}

// ميدلوير - super_admin فقط
function requireSuper(req, res, next) {
  if (!req.session.admin || req.session.admin.role !== 'super_admin') {
    return res.status(403).render('error', { message: 'صلاحيات غير كافية', code: 403 });
  }
  next();
}

// تسجيل الدخول
router.get('/login', (req, res) => {
  if (req.session.admin) return res.redirect('/admin');
  res.render('admin/login', { error: null });
});

router.post('/login', (req, res) => {
  const { username, password } = req.body;
  const admin = db.prepare('SELECT * FROM admins WHERE username = ? AND active = 1').get(username);
  if (!admin || !bcrypt.compareSync(password, admin.password_hash)) {
    return res.render('admin/login', { error: 'بيانات الدخول غير صحيحة' });
  }
  req.session.admin = {
    id: admin.id,
    username: admin.username,
    full_name: admin.full_name,
    role: admin.role
  };
  res.redirect('/admin');
});

router.post('/logout', (req, res) => {
  req.session.destroy(() => res.redirect('/admin/login'));
});

// لوحة التحكم الرئيسية
router.get('/', requireAuth, (req, res) => {
  const stats = {
    total_registrations: db.prepare('SELECT COUNT(*) AS c FROM registrations').get().c,
    pending: db.prepare("SELECT COUNT(*) AS c FROM registrations WHERE status = 'pending'").get().c,
    awaiting: db.prepare("SELECT COUNT(*) AS c FROM registrations WHERE status = 'awaiting_payment'").get().c,
    paid: db.prepare("SELECT COUNT(*) AS c FROM registrations WHERE status IN ('paid', 'active')").get().c,
    total_revenue: db.prepare("SELECT COALESCE(SUM(total_amount), 0) AS s FROM registrations WHERE status IN ('paid', 'active')").get().s,
    students_count: db.prepare('SELECT COUNT(*) AS c FROM students').get().c,
    parents_count: db.prepare('SELECT COUNT(*) AS c FROM parents').get().c
  };

  const recentRegs = db.prepare(`
    SELECT r.*, s.full_name AS student_name, p.phone AS parent_phone,
           sp.name_ar AS sport_name
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    ORDER BY r.created_at DESC
    LIMIT 10
  `).all();

  // الرياضات الأكثر إقبالًا
  const topSports = db.prepare(`
    SELECT sp.name_ar, sp.icon, COUNT(*) AS reg_count
    FROM registrations r
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    GROUP BY sp.id
    ORDER BY reg_count DESC
    LIMIT 6
  `).all();

  res.render('admin/dashboard', { stats, recentRegs, topSports });
});

// قائمة التسجيلات
router.get('/registrations', requireAuth, (req, res) => {
  const { status, sport, search } = req.query;
  let query = `
    SELECT r.*, s.full_name AS student_name, s.age AS student_age, s.gender AS student_gender,
           p.full_name AS parent_name, p.phone AS parent_phone,
           sl.day_group, sl.start_time, sl.end_time,
           sp.name_ar AS sport_name, sp.icon AS sport_icon
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    WHERE 1=1
  `;
  const params = [];
  if (status) { query += ' AND r.status = ?'; params.push(status); }
  if (sport) { query += ' AND sp.id = ?'; params.push(sport); }
  if (search) {
    query += ' AND (s.full_name LIKE ? OR p.full_name LIKE ? OR p.phone LIKE ? OR r.reference LIKE ?)';
    const term = `%${search}%`;
    params.push(term, term, term, term);
  }
  query += ' ORDER BY r.created_at DESC';

  const registrations = db.prepare(query).all(...params);
  const sports = db.prepare('SELECT id, name_ar FROM sports ORDER BY name_ar').all();

  res.render('admin/registrations', {
    registrations,
    sports,
    filters: { status: status || '', sport: sport || '', search: search || '' }
  });
});

// تفاصيل تسجيل
router.get('/registrations/:id', requireAuth, (req, res) => {
  const reg = db.prepare(`
    SELECT r.*, s.full_name AS student_name, s.age AS student_age, s.gender AS student_gender,
           s.birth_date, s.health_notes,
           p.full_name AS parent_name, p.phone AS parent_phone, p.email AS parent_email, p.national_id,
           sl.day_group, sl.start_time, sl.end_time, sl.capacity,
           sp.name_ar AS sport_name, sp.icon AS sport_icon, sp.monthly_price
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    WHERE r.id = ?
  `).get(req.params.id);

  if (!reg) return res.status(404).render('error', { message: 'التسجيل غير موجود', code: 404 });

  const attendance = db.prepare(`
    SELECT a.*, ad.full_name AS recorded_by_name
    FROM attendance a
    LEFT JOIN admins ad ON ad.id = a.recorded_by
    WHERE a.registration_id = ?
    ORDER BY a.session_date DESC
  `).all(req.params.id);

  res.render('admin/registration-detail', { reg, attendance });
});

// تحديث حالة التسجيل
router.post('/registrations/:id/status', requireAuth, (req, res) => {
  const { status, admin_note } = req.body;
  const valid = ['pending', 'awaiting_payment', 'paid', 'active', 'expired', 'cancelled'];
  if (!valid.includes(status)) {
    return res.status(400).send('حالة غير صحيحة');
  }
  db.prepare(`
    UPDATE registrations SET status = ?, admin_note = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
  `).run(status, admin_note || null, req.params.id);
  res.redirect(`/admin/registrations/${req.params.id}`);
});

// تسجيل حضور
router.post('/registrations/:id/attendance', requireAuth, (req, res) => {
  const { session_date, status, note } = req.body;
  try {
    db.prepare(`
      INSERT INTO attendance (registration_id, session_date, status, note, recorded_by)
      VALUES (?, ?, ?, ?, ?)
      ON CONFLICT(registration_id, session_date) DO UPDATE SET
        status = excluded.status,
        note = excluded.note,
        recorded_by = excluded.recorded_by
    `).run(req.params.id, session_date, status, note || null, req.session.admin.id);
  } catch (e) {
    console.error(e);
  }
  res.redirect(`/admin/registrations/${req.params.id}`);
});

// المواعيد والسعات
router.get('/slots', requireAuth, (req, res) => {
  const slots = db.prepare(`
    SELECT s.*, sp.name_ar AS sport_name, sp.icon AS sport_icon
    FROM schedule_slots s
    JOIN sports sp ON sp.id = s.sport_id
    ORDER BY
      CASE s.day_group
        WHEN 'sat_mon_wed' THEN 1
        WHEN 'sun_tue_thu' THEN 2
        WHEN 'fri' THEN 3
        WHEN 'sat_special' THEN 4
      END,
      s.start_time
  `).all();

  const enriched = slots.map(s => ({ ...s, ...slotCapacityInfo(s.id) }));
  res.render('admin/slots', { slots: enriched });
});

// تعديل سعة موعد
router.post('/slots/:id/capacity', requireAuth, (req, res) => {
  const { capacity, active } = req.body;
  db.prepare('UPDATE schedule_slots SET capacity = ?, active = ? WHERE id = ?')
    .run(parseInt(capacity, 10), active === '1' ? 1 : 0, req.params.id);
  res.redirect('/admin/slots');
});

// الرياضات
router.get('/sports', requireAuth, (req, res) => {
  const sports = db.prepare(`
    SELECT s.*, COUNT(DISTINCT sl.id) AS slots_count,
           COUNT(DISTINCT r.id) AS registrations_count
    FROM sports s
    LEFT JOIN schedule_slots sl ON sl.sport_id = s.id
    LEFT JOIN registrations r ON r.slot_id = sl.id
    GROUP BY s.id
    ORDER BY s.name_ar
  `).all();
  res.render('admin/sports', { sports });
});

router.post('/sports/:id/update', requireAuth, (req, res) => {
  const { monthly_price, active } = req.body;
  db.prepare('UPDATE sports SET monthly_price = ?, active = ? WHERE id = ?')
    .run(parseInt(monthly_price, 10), active === '1' ? 1 : 0, req.params.id);
  res.redirect('/admin/sports');
});

// الإعدادات
router.get('/settings', requireAuth, (req, res) => {
  res.render('admin/settings', { saved: req.query.saved });
});

router.post('/settings', requireAuth, (req, res) => {
  const stmt = db.prepare('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)');
  db.transaction(() => {
    for (const [key, value] of Object.entries(req.body)) {
      stmt.run(key, value);
    }
  })();
  res.redirect('/admin/settings?saved=1');
});

// إدارة المستخدمين (super_admin فقط)
router.get('/users', requireAuth, requireSuper, (req, res) => {
  const users = db.prepare('SELECT id, username, full_name, role, active, created_at FROM admins ORDER BY created_at DESC').all();
  res.render('admin/users', { users, error: null, saved: req.query.saved });
});

router.post('/users', requireAuth, requireSuper, (req, res) => {
  const { username, password, full_name, role } = req.body;
  if (!username || !password || !full_name) {
    const users = db.prepare('SELECT id, username, full_name, role, active, created_at FROM admins ORDER BY created_at DESC').all();
    return res.render('admin/users', { users, error: 'جميع الحقول مطلوبة', saved: false });
  }
  try {
    const hash = bcrypt.hashSync(password, 10);
    db.prepare('INSERT INTO admins (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)')
      .run(username, hash, full_name, role || 'admin');
    res.redirect('/admin/users?saved=1');
  } catch (e) {
    const users = db.prepare('SELECT id, username, full_name, role, active, created_at FROM admins ORDER BY created_at DESC').all();
    res.render('admin/users', { users, error: 'اسم المستخدم موجود مسبقًا', saved: false });
  }
});

router.post('/users/:id/toggle', requireAuth, requireSuper, (req, res) => {
  const u = db.prepare('SELECT active FROM admins WHERE id = ?').get(req.params.id);
  if (u) db.prepare('UPDATE admins SET active = ? WHERE id = ?').run(u.active ? 0 : 1, req.params.id);
  res.redirect('/admin/users');
});

// تصدير CSV للتسجيلات
router.get('/export/registrations.csv', requireAuth, (req, res) => {
  const rows = db.prepare(`
    SELECT r.reference, s.full_name AS student_name, s.age, s.gender,
           p.full_name AS parent_name, p.phone, sp.name_ar AS sport,
           sl.day_group, sl.start_time, sl.end_time,
           r.package_months, r.total_amount, r.status, r.created_at
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    ORDER BY r.created_at DESC
  `).all();

  const headers = ['رقم التسجيل', 'اسم الطالب', 'العمر', 'الجنس', 'ولي الأمر', 'الجوال',
                   'الرياضة', 'الأيام', 'من', 'إلى', 'أشهر', 'المبلغ', 'الحالة', 'تاريخ التسجيل'];
  const csv = [headers.join(',')]
    .concat(rows.map(r => Object.values(r).map(v => `"${String(v ?? '').replace(/"/g, '""')}"`).join(',')))
    .join('\n');
  res.setHeader('Content-Type', 'text/csv; charset=utf-8');
  res.setHeader('Content-Disposition', 'attachment; filename=registrations.csv');
  res.send('﻿' + csv);
});

module.exports = router;
