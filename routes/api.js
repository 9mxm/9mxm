// واجهات JSON للاستخدام من الواجهة الأمامية
const express = require('express');
const db = require('../lib/db');
const { slotCapacityInfo } = require('../lib/helpers');

const router = express.Router();

// قائمة الرياضات
router.get('/sports', (req, res) => {
  const sports = db.prepare('SELECT * FROM sports WHERE active = 1 ORDER BY name_ar').all();
  res.json(sports);
});

// قائمة المواعيد لرياضة محددة
router.get('/sports/:id/slots', (req, res) => {
  const { age, gender } = req.query;
  let query = `
    SELECT s.*, sp.name_ar AS sport_name
    FROM schedule_slots s
    JOIN sports sp ON sp.id = s.sport_id
    WHERE s.sport_id = ? AND s.active = 1
  `;
  const params = [req.params.id];
  if (age) {
    query += ' AND (s.age_min IS NULL OR s.age_min <= ?) AND (s.age_max IS NULL OR s.age_max >= ?)';
    params.push(age, age);
  }
  if (gender) {
    query += " AND (s.gender = 'mixed' OR s.gender = ?)";
    params.push(gender);
  }
  query += `
    ORDER BY
      CASE s.day_group
        WHEN 'sat_mon_wed' THEN 1
        WHEN 'sun_tue_thu' THEN 2
        WHEN 'fri' THEN 3
        WHEN 'sat_special' THEN 4
      END, s.start_time
  `;
  const slots = db.prepare(query).all(...params);
  const enriched = slots.map(s => ({ ...s, ...slotCapacityInfo(s.id) }));
  res.json(enriched);
});

module.exports = router;
