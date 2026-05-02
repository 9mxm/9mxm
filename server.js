const path = require('path');
const fs = require('fs');
const express = require('express');
const session = require('express-session');
const SQLiteStore = require('connect-sqlite3')(session);

const publicRoutes = require('./routes/public');
const adminRoutes = require('./routes/admin');
const apiRoutes = require('./routes/api');

const app = express();
const PORT = process.env.PORT || 3000;

// المسارات الأساسية
const DATA_DIR = path.join(__dirname, 'data');
const UPLOADS_DIR = path.join(__dirname, 'public', 'uploads');
[DATA_DIR, UPLOADS_DIR].forEach(d => {
  if (!fs.existsSync(d)) fs.mkdirSync(d, { recursive: true });
});

// تأكد من وجود قاعدة البيانات (تهيئة تلقائية في أول تشغيل)
const dbFile = path.join(DATA_DIR, 'academy.db');
if (!fs.existsSync(dbFile)) {
  console.log('🔄 لم يتم العثور على قاعدة البيانات. جاري التهيئة...');
  require('./scripts/init-db.js');
}

// إعداد العرض (EJS)
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// الميدلوير
app.use(express.urlencoded({ extended: true, limit: '10mb' }));
app.use(express.json({ limit: '10mb' }));
app.use(express.static(path.join(__dirname, 'public')));
app.use('/uploads', express.static(UPLOADS_DIR));

app.use(session({
  store: new SQLiteStore({ db: 'sessions.db', dir: DATA_DIR }),
  secret: process.env.SESSION_SECRET || 'fast1-academy-dev-secret-change-me',
  resave: false,
  saveUninitialized: false,
  cookie: {
    maxAge: 1000 * 60 * 60 * 24 * 7,
    httpOnly: true,
    sameSite: 'lax'
  }
}));

// متغيرات مشتركة لجميع الصفحات
const helpers = require('./lib/helpers');
app.use((req, res, next) => {
  res.locals.helpers = helpers;
  res.locals.settings = helpers.getAllSettings();
  res.locals.currentUser = req.session.admin || null;
  res.locals.path = req.path;
  next();
});

// المسارات
app.use('/', publicRoutes);
app.use('/admin', adminRoutes);
app.use('/api', apiRoutes);

// 404
app.use((req, res) => {
  res.status(404).render('error', { message: 'الصفحة غير موجودة', code: 404 });
});

// معالج الأخطاء
app.use((err, req, res, next) => {
  console.error(err);
  res.status(500).render('error', { message: err.message || 'حدث خطأ في الخادم', code: 500 });
});

app.listen(PORT, '0.0.0.0', () => {
  const os = require('os');
  const nets = os.networkInterfaces();
  console.log(`🚀 الخادم يعمل على المنفذ ${PORT}`);
  console.log(`   - محلي:     http://localhost:${PORT}`);
  for (const name of Object.keys(nets)) {
    for (const net of nets[name]) {
      if (net.family === 'IPv4' && !net.internal) {
        console.log(`   - شبكة:     http://${net.address}:${PORT}  ← افتح من الجوال`);
      }
    }
  }
  console.log(`👤 لوحة الإدارة: /admin/login`);
});
