const express = require('express');
const path = require('path');
const fs = require('fs');
const multer = require('multer');
const db = require('../lib/db');
const { generateReference, slotCapacityInfo } = require('../lib/helpers');

const router = express.Router();

// إعدادات رفع الملفات (إيصال الدفع)
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const dir = path.join(__dirname, '..', 'public', 'uploads', 'receipts');
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    const safe = `receipt-${Date.now()}-${Math.random().toString(36).slice(2, 8)}${ext}`;
    cb(null, safe);
  }
});
const upload = multer({
  storage,
  limits: { fileSize: 5 * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    const ok = /\.(jpg|jpeg|png|pdf|webp)$/i.test(file.originalname);
    cb(ok ? null : new Error('نوع الملف غير مدعوم'), ok);
  }
});

// الصفحة الرئيسية
router.get('/', (req, res) => {
  const sports = db.prepare('SELECT * FROM sports WHERE active = 1 ORDER BY id').all();
  res.render('public/home', { sports });
});

// عرض الجدول الكامل
router.get('/schedule', (req, res) => {
  const slots = db.prepare(`
    SELECT s.*, sp.name_ar AS sport_name, sp.icon AS sport_icon, sp.monthly_price
    FROM schedule_slots s
    JOIN sports sp ON sp.id = s.sport_id
    WHERE s.active = 1
    ORDER BY
      CASE s.day_group
        WHEN 'sat_mon_wed' THEN 1
        WHEN 'sun_tue_thu' THEN 2
        WHEN 'fri' THEN 3
        WHEN 'sat_special' THEN 4
      END,
      s.start_time
  `).all();

  // تجميع حسب اليوم ثم الوقت
  const grouped = {};
  for (const s of slots) {
    if (!grouped[s.day_group]) grouped[s.day_group] = {};
    if (!grouped[s.day_group][s.start_time]) grouped[s.day_group][s.start_time] = [];
    grouped[s.day_group][s.start_time].push(s);
  }
  res.render('public/schedule', { grouped });
});

// صفحة التسجيل - الخطوة 1
router.get('/register', (req, res) => {
  if (res.locals.settings.registration_open !== '1') {
    return res.render('public/closed');
  }
  const sports = db.prepare('SELECT * FROM sports WHERE active = 1 ORDER BY name_ar').all();
  res.render('public/register', { sports, formData: {}, errors: {} });
});

// API للحصول على المواعيد المتاحة حسب الرياضة والعمر والجنس
router.get('/available-slots', (req, res) => {
  const { sport_id, age, gender } = req.query;
  if (!sport_id || !age) return res.json([]);

  const ageNum = parseInt(age, 10);
  const slots = db.prepare(`
    SELECT s.*, sp.name_ar AS sport_name, sp.monthly_price
    FROM schedule_slots s
    JOIN sports sp ON sp.id = s.sport_id
    WHERE s.sport_id = ?
      AND s.active = 1
      AND (s.age_min IS NULL OR s.age_min <= ?)
      AND (s.age_max IS NULL OR s.age_max >= ?)
      AND (s.gender = 'mixed' OR s.gender = ? OR ? = '')
    ORDER BY
      CASE s.day_group
        WHEN 'sat_mon_wed' THEN 1
        WHEN 'sun_tue_thu' THEN 2
        WHEN 'fri' THEN 3
        WHEN 'sat_special' THEN 4
      END,
      s.start_time
  `).all(sport_id, ageNum, ageNum, gender || '', gender || '');

  // حساب السعة
  const enriched = slots.map(s => ({ ...s, ...slotCapacityInfo(s.id) }));
  res.json(enriched);
});

// إرسال نموذج التسجيل
router.post('/register', upload.single('payment_receipt'), (req, res) => {
  const {
    parent_name, parent_phone, parent_id_number, parent_email,
    student_name, student_age, student_gender, student_birth, health_notes,
    sport_id, slot_id, package_months, payment_method, payment_note
  } = req.body;

  const errors = {};
  if (!parent_name) errors.parent_name = 'مطلوب';
  if (!parent_phone || !/^05\d{8}$/.test(parent_phone)) errors.parent_phone = 'رقم جوال سعودي غير صحيح';
  if (!student_name) errors.student_name = 'مطلوب';
  if (!student_age || student_age < 3 || student_age > 65) errors.student_age = 'عمر غير صحيح';
  if (!['male', 'female'].includes(student_gender)) errors.student_gender = 'مطلوب';
  if (!sport_id) errors.sport_id = 'مطلوب';
  if (!slot_id) errors.slot_id = 'مطلوب';

  // التحقق من السعة
  if (slot_id && !errors.slot_id) {
    const cap = slotCapacityInfo(slot_id);
    if (cap.remaining <= 0) errors.slot_id = 'هذا الموعد مكتمل العدد';
  }

  // التحقق من السعر
  const sport = sport_id ? db.prepare('SELECT monthly_price FROM sports WHERE id = ?').get(sport_id) : null;
  if (!sport) errors.sport_id = 'رياضة غير موجودة';

  if (Object.keys(errors).length > 0) {
    const sports = db.prepare('SELECT * FROM sports WHERE active = 1 ORDER BY name_ar').all();
    return res.status(400).render('public/register', {
      sports,
      formData: req.body,
      errors
    });
  }

  const months = Math.max(1, Math.min(12, parseInt(package_months || '1', 10)));
  const totalAmount = sport.monthly_price * months;
  const reference = generateReference();
  const receiptPath = req.file ? `/uploads/receipts/${req.file.filename}` : null;

  // معاملة لإدراج كل البيانات
  const insertParent = db.prepare(`
    INSERT INTO parents (full_name, phone, national_id, email)
    VALUES (?, ?, ?, ?)
  `);
  const insertStudent = db.prepare(`
    INSERT INTO students (parent_id, full_name, birth_date, age, gender, health_notes)
    VALUES (?, ?, ?, ?, ?, ?)
  `);
  const insertReg = db.prepare(`
    INSERT INTO registrations (reference, student_id, slot_id, package_months, total_amount, status, payment_method, payment_receipt, payment_note)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);

  let registrationId;
  db.transaction(() => {
    // التحقق إذا كان ولي الأمر مسجل سابقًا
    let parent = db.prepare('SELECT id FROM parents WHERE phone = ?').get(parent_phone);
    let parentId;
    if (parent) {
      parentId = parent.id;
    } else {
      const r = insertParent.run(parent_name, parent_phone, parent_id_number || null, parent_email || null);
      parentId = r.lastInsertRowid;
    }

    const studentResult = insertStudent.run(
      parentId, student_name, student_birth || null,
      parseInt(student_age, 10), student_gender, health_notes || null
    );

    const status = receiptPath ? 'pending' : 'awaiting_payment';
    const regResult = insertReg.run(
      reference, studentResult.lastInsertRowid, parseInt(slot_id, 10),
      months, totalAmount, status,
      payment_method || 'bank_transfer', receiptPath, payment_note || null
    );
    registrationId = regResult.lastInsertRowid;
  })();

  res.redirect(`/confirmation/${reference}`);
});

// صفحة تأكيد التسجيل
router.get('/confirmation/:reference', (req, res) => {
  const reg = db.prepare(`
    SELECT r.*, s.full_name AS student_name, s.age AS student_age, s.gender AS student_gender,
           p.full_name AS parent_name, p.phone AS parent_phone,
           sl.day_group, sl.start_time, sl.end_time,
           sp.name_ar AS sport_name, sp.icon AS sport_icon
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    WHERE r.reference = ?
  `).get(req.params.reference);

  if (!reg) {
    return res.status(404).render('error', { message: 'رقم التسجيل غير موجود', code: 404 });
  }
  res.render('public/confirmation', { reg });
});

// صفحة الاستعلام عن طلب
router.get('/lookup', (req, res) => {
  res.render('public/lookup', { reg: null, error: null });
});

router.post('/lookup', (req, res) => {
  const { reference, phone } = req.body;
  const reg = db.prepare(`
    SELECT r.*, s.full_name AS student_name, p.phone AS parent_phone,
           sl.day_group, sl.start_time, sl.end_time, sp.name_ar AS sport_name
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN parents p ON p.id = s.parent_id
    JOIN schedule_slots sl ON sl.id = r.slot_id
    JOIN sports sp ON sp.id = sl.sport_id
    WHERE r.reference = ? AND p.phone = ?
  `).get(reference, phone);

  if (!reg) {
    return res.render('public/lookup', { reg: null, error: 'لم يتم العثور على تسجيل بهذه البيانات' });
  }
  res.render('public/lookup', { reg, error: null });
});

module.exports = router;
