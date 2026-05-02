// تهيئة قاعدة البيانات وزرع بيانات الجدول الفعلي للأكاديمية
const fs = require('fs');
const path = require('path');
const Database = require('better-sqlite3');
const bcrypt = require('bcryptjs');

const DATA_DIR = path.join(__dirname, '..', 'data');
if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });

const dbPath = path.join(DATA_DIR, 'academy.db');
const fresh = process.argv.includes('--fresh');
if (fresh && fs.existsSync(dbPath)) {
  fs.unlinkSync(dbPath);
  console.log('🗑️  تم حذف قاعدة البيانات القديمة');
}

const db = new Database(dbPath);
db.pragma('journal_mode = WAL');
db.pragma('foreign_keys = ON');

const schema = fs.readFileSync(path.join(__dirname, '..', 'db', 'schema.sql'), 'utf8');
db.exec(schema);
console.log('✅ تم إنشاء الجداول');

// الرياضات (مأخوذة من الجدول الفعلي للأكاديمية)
const sports = [
  { name_ar: 'كرة قدم', slug: 'football', icon: '⚽', monthly_price: 250, description: 'تدريبات كرة قدم لجميع الأعمار' },
  { name_ar: 'سباحة', slug: 'swimming', icon: '🏊', monthly_price: 300, description: 'تدريبات سباحة في المسبح' },
  { name_ar: 'كاراتيه - حزام أبيض', slug: 'karate-white', icon: '🥋', monthly_price: 220, description: 'كاراتيه للمبتدئين' },
  { name_ar: 'كاراتيه - حزام ألوان', slug: 'karate-color', icon: '🥋', monthly_price: 250, description: 'كاراتيه لذوي الحزام الملون' },
  { name_ar: 'جمباز مبتدئين', slug: 'gym-beginner', icon: '🤸', monthly_price: 230, description: 'جمباز للمبتدئين' },
  { name_ar: 'جمباز متقدمين', slug: 'gym-advanced', icon: '🤸', monthly_price: 270, description: 'جمباز للمتقدمين' },
  { name_ar: 'بوكس', slug: 'boxing', icon: '🥊', monthly_price: 240, description: 'تدريب الملاكمة' },
  { name_ar: 'كيك بوكس', slug: 'kickboxing', icon: '🥊', monthly_price: 240, description: 'كيك بوكسينج' },
  { name_ar: 'كروس فيت', slug: 'crossfit', icon: '🏋️', monthly_price: 250, description: 'كروس فيت' },
  { name_ar: 'فتنس', slug: 'fitness', icon: '💪', monthly_price: 220, description: 'لياقة بدنية' },
  { name_ar: 'باركور', slug: 'parkour', icon: '🤾', monthly_price: 260, description: 'تدريبات باركور' },
  { name_ar: 'رسم وأشغال فنية', slug: 'art', icon: '🎨', monthly_price: 180, description: 'رسم وأشغال يدوية' },
  { name_ar: 'لغة إنجليزية', slug: 'english', icon: '📚', monthly_price: 200, description: 'تعليم اللغة الإنجليزية' },
  { name_ar: 'تحفيظ قرآن', slug: 'quran', icon: '📖', monthly_price: 150, description: 'تحفيظ قرآن كريم' },
  { name_ar: 'تجهيزي سباحة', slug: 'swim-prep', icon: '🏊', monthly_price: 320, description: 'تجهيز للسباحة الاحترافية' },
  { name_ar: 'فريق السباحة', slug: 'swim-team', icon: '🏊', monthly_price: 400, description: 'فريق السباحة' },
  { name_ar: 'تدريب خاص سباحة', slug: 'swim-private', icon: '🏊', monthly_price: 600, description: 'تدريب سباحة خاص' },
  { name_ar: 'سباحة للكبار', slug: 'swim-adults', icon: '🏊', monthly_price: 350, description: 'سباحة للبالغين' },
  { name_ar: 'فقرات حرة (جمعة)', slug: 'free-friday', icon: '⭐', monthly_price: 100, description: 'فقرات مفتوحة يوم الجمعة' },
  { name_ar: 'سيدات - تدريب نسائي', slug: 'ladies', icon: '👩', monthly_price: 280, description: 'تدريب للسيدات تحت إشراف مدربات' }
];

const insertSport = db.prepare(`
  INSERT INTO sports (name_ar, slug, icon, description, monthly_price)
  VALUES (@name_ar, @slug, @icon, @description, @monthly_price)
`);

const sportIds = {};
db.transaction(() => {
  for (const s of sports) {
    const result = insertSport.run(s);
    sportIds[s.slug] = result.lastInsertRowid;
  }
})();
console.log(`✅ تم إضافة ${sports.length} رياضة`);

// المواعيد - مأخوذة من جدول الأكاديمية في الصورة
// أيام السبت/الاثنين/الأربعاء و الأحد/الثلاثاء/الخميس لها نفس البنية تقريبًا
const slots = [];

const eveningSlots = [
  // الساعة 4 مساءً
  { sport: 'football', start: '16:00', end: '17:00', age_min: 3, age_max: 6, day: 'sat_mon_wed' },
  { sport: 'karate-white', start: '16:00', end: '17:00', age_min: 4, age_max: 14, day: 'sat_mon_wed' },
  { sport: 'gym-beginner', start: '16:00', end: '17:00', age_min: 4, age_max: 12, day: 'sat_mon_wed' },
  { sport: 'art', start: '16:00', end: '17:00', age_min: 5, age_max: 14, day: 'sat_mon_wed' },
  { sport: 'english', start: '16:00', end: '17:00', age_min: 6, age_max: 14, day: 'sat_mon_wed' },

  // الساعة 5 مساءً
  { sport: 'football', start: '17:00', end: '18:00', age_min: 7, age_max: 10, day: 'sat_mon_wed' },
  { sport: 'karate-white', start: '17:00', end: '18:00', age_min: 4, age_max: 14, day: 'sat_mon_wed' },
  { sport: 'gym-beginner', start: '17:00', end: '18:00', age_min: 4, age_max: 12, day: 'sat_mon_wed' },
  { sport: 'art', start: '17:00', end: '18:00', age_min: 5, age_max: 14, day: 'sat_mon_wed' },
  { sport: 'english', start: '17:00', end: '18:00', age_min: 6, age_max: 14, day: 'sat_mon_wed' },

  // الساعة 6 مساءً
  { sport: 'football', start: '18:00', end: '19:00', age_min: 11, age_max: 15, day: 'sat_mon_wed' },
  { sport: 'karate-color', start: '18:00', end: '19:00', age_min: 8, age_max: 18, day: 'sat_mon_wed' },
  { sport: 'gym-advanced', start: '18:00', end: '19:00', age_min: 8, age_max: 18, day: 'sat_mon_wed' },

  // الساعة 7 مساءً
  { sport: 'swimming', start: '19:00', end: '20:00', age_min: 6, age_max: 18, day: 'sat_mon_wed' },
  { sport: 'karate-white', start: '19:00', end: '20:00', age_min: 12, age_max: 25, day: 'sat_mon_wed' },
  { sport: 'boxing', start: '19:00', end: '20:00', age_min: 14, age_max: 40, day: 'sat_mon_wed' },
  { sport: 'kickboxing', start: '19:00', end: '20:00', age_min: 14, age_max: 40, day: 'sat_mon_wed' },
  { sport: 'crossfit', start: '19:00', end: '20:00', age_min: 14, age_max: 50, day: 'sat_mon_wed' },
  { sport: 'fitness', start: '19:00', end: '20:00', age_min: 14, age_max: 50, day: 'sat_mon_wed' },
  { sport: 'parkour', start: '19:00', end: '20:00', age_min: 10, age_max: 25, day: 'sat_mon_wed' },
  { sport: 'swim-private', start: '19:00', end: '20:00', age_min: 4, age_max: 60, day: 'sat_mon_wed', capacity: 4 },

  // الساعة 8 مساءً
  { sport: 'swimming', start: '20:00', end: '21:00', age_min: 6, age_max: 18, day: 'sat_mon_wed' },
  { sport: 'karate-white', start: '20:00', end: '21:00', age_min: 12, age_max: 25, day: 'sat_mon_wed' },
  { sport: 'boxing', start: '20:00', end: '21:00', age_min: 14, age_max: 40, day: 'sat_mon_wed' },
  { sport: 'kickboxing', start: '20:00', end: '21:00', age_min: 14, age_max: 40, day: 'sat_mon_wed' },
  { sport: 'crossfit', start: '20:00', end: '21:00', age_min: 14, age_max: 50, day: 'sat_mon_wed' },
  { sport: 'fitness', start: '20:00', end: '21:00', age_min: 14, age_max: 50, day: 'sat_mon_wed' },
  { sport: 'parkour', start: '20:00', end: '21:00', age_min: 10, age_max: 25, day: 'sat_mon_wed' },
  { sport: 'swim-private', start: '20:00', end: '21:00', age_min: 4, age_max: 60, day: 'sat_mon_wed', capacity: 4 },

  // الساعة 9 مساءً
  { sport: 'swim-prep', start: '21:00', end: '22:00', age_min: 8, age_max: 18, day: 'sat_mon_wed' },
  { sport: 'swim-team', start: '21:00', end: '22:00', age_min: 10, age_max: 18, day: 'sat_mon_wed' },
  { sport: 'swim-private', start: '21:00', end: '22:00', age_min: 4, age_max: 60, day: 'sat_mon_wed', capacity: 4 }
];

// تكرار نفس المواعيد لمجموعة الأحد/الثلاثاء/الخميس
for (const s of eveningSlots) {
  slots.push({ ...s, day: 'sat_mon_wed' });
  slots.push({ ...s, day: 'sun_tue_thu' });
}

// إضافات خاصة لأيام الأحد/الثلاثاء/الخميس من الجدول
slots.push({ sport: 'quran', start: '16:00', end: '17:00', age_min: 5, age_max: 14, day: 'sun_tue_thu' });
slots.push({ sport: 'swim-adults', start: '21:00', end: '22:00', age_min: 18, age_max: 60, day: 'sun_tue_thu' });

// مواعيد الجمعة الخاصة
slots.push({ sport: 'free-friday', start: '14:00', end: '17:00', age_min: 5, age_max: 18, day: 'fri', notes: 'فقرات حرة', capacity: 50 });
slots.push({ sport: 'ladies', start: '19:00', end: '21:00', age_min: 15, age_max: 60, gender: 'female', day: 'fri', notes: 'تحت إشراف مدربات' });

// مواعيد السبت الخاصة للسيدات
slots.push({ sport: 'ladies', start: '12:00', end: '15:00', age_min: 15, age_max: 60, gender: 'female', day: 'sat_special', notes: 'تحت إشراف مدربات' });

const insertSlot = db.prepare(`
  INSERT INTO schedule_slots (sport_id, day_group, start_time, end_time, age_min, age_max, gender, capacity, notes)
  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
`);

db.transaction(() => {
  for (const s of slots) {
    const sportId = sportIds[s.sport];
    if (!sportId) {
      console.warn(`⚠️  رياضة غير موجودة: ${s.sport}`);
      continue;
    }
    insertSlot.run(
      sportId,
      s.day,
      s.start,
      s.end,
      s.age_min,
      s.age_max,
      s.gender || 'mixed',
      s.capacity || 20,
      s.notes || null
    );
  }
})();
console.log(`✅ تم إضافة ${slots.length} موعد`);

// حساب المدير الافتراضي
const adminPassword = process.env.ADMIN_PASSWORD || 'admin123';
const passwordHash = bcrypt.hashSync(adminPassword, 10);
db.prepare(`
  INSERT OR IGNORE INTO admins (username, password_hash, full_name, role)
  VALUES (?, ?, ?, ?)
`).run('admin', passwordHash, 'مدير النظام', 'super_admin');
console.log(`✅ حساب المدير: admin / ${adminPassword}`);

// الإعدادات الافتراضية
const settings = [
  ['academy_name', 'أكاديمية Fast 1 الرياضية'],
  ['branch_name', 'فرع الرمال'],
  ['phone', '0546660578'],
  ['director', 'د/ محمد أبو سريع'],
  ['bank_name', 'البنك الأهلي السعودي'],
  ['bank_iban', 'SAxx xxxx xxxx xxxx xxxx xxxx'],
  ['bank_account_holder', 'أكاديمية Fast 1'],
  ['registration_open', '1'],
  ['program_start_note', 'الأنشطة التعليمية تبدأ من بداية شهر 5 بعد اكتمال التسجيل']
];
const insertSetting = db.prepare('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)');
db.transaction(() => {
  for (const [k, v] of settings) insertSetting.run(k, v);
})();
console.log('✅ تم تهيئة الإعدادات');

console.log('\n🎉 تم إنشاء قاعدة البيانات بنجاح في:', dbPath);
db.close();
