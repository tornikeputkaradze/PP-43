-- ===== ლექცია 34 — სასტუმროს ჯავშნების ბაზა =====
-- გაშვება: lesson34 ბაზაში (pgAdmin Query Tool ან psql: \c lesson34)

-- ============================================================
-- ნაწილი 0 — რატომ რამდენიმე ცხრილი
-- 1) guest_phones არღვევს 1NF-ს: ერთ უჯრაში ორი მნიშვნელობაა
--    ('599111222, 577000111'). 1NF-ის წესი: ერთი უჯრა — ერთი მნიშვნელობა.
--    ამიტომ ტელეფონები გადაგვაქვს guests-ში, თითო ტელეფონი — თითო მწკრივში.
-- 2) ტრანზიტული დამოკიდებულება: room -> room_type -> price_per_night.
--    ფასი ოთახის თვისება არაა — ის ტიპის თვისებაა, ამიტომ room_types-ში გადადის.
-- 3) ჩამატების ანომალია: ახალი ტიპი (მაგ. „ლუქსი“) ვერ ჩაიწერება,
--    სანამ არავინ დაჯავშნავს ოთახს — ბრტყელ ფურცელში ფაქტი მხოლოდ
--    ჯავშნის მწკრივში არსებობს. განახლების ანომალია: სტანდარტულის ფასის
--    შეცვლა ორ მწკრივში უნდა გაკეთდეს (ჯავშნები 1 და 5); თუ ერთი
--    გამოგვრჩება — ერთ ტიპს ორი სხვადასხვა ფასი ექნება.
-- 4) room_types აგვარებს ტრანზიტულ დამოკიდებულებას და ჩამატების ანომალიას;
--    rooms აკავშირებს ოთახს ტიპთან; guests აგვარებს 1NF-ს;
--    bookings ინახავს თარიღებს და სტატუსს (N:M კავშირის დამაკავშირებელი ცხრილი).
-- ============================================================

-- ===== ნაწილი 1 — სქემა: ოთხი ცხრილი =====
-- წაშლა: ჯერ შვილები, შემდეგ მშობლები (FK-ების გამო).
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS guests;
DROP TABLE IF EXISTS room_types;

-- 1.1 room_types — მშობელი rooms-ისთვის
CREATE TABLE room_types (
    id              SERIAL        PRIMARY KEY,
    name            VARCHAR(50)   NOT NULL UNIQUE,
    capacity        SMALLINT      NOT NULL CHECK (capacity > 0),
    price_per_night NUMERIC(7,2)  NOT NULL CHECK (price_per_night > 0)
);

-- 1.2 rooms — number ბუნებრივი გასაღებია; FK → room_types.id (ნაგულისხმევი NO ACTION)
CREATE TABLE rooms (
    number       VARCHAR(10)  PRIMARY KEY,
    floor        SMALLINT     NOT NULL,
    room_type_id INTEGER      NOT NULL REFERENCES room_types (id)
);

-- 1.3 guests
CREATE TABLE guests (
    id         SERIAL        PRIMARY KEY,
    first_name VARCHAR(50)   NOT NULL,
    last_name  VARCHAR(50)   NOT NULL,
    email      VARCHAR(100)  NOT NULL UNIQUE,
    phone      VARCHAR(20),
    country    VARCHAR(50)
);

-- 1.4 bookings — ორი FK; ისტორიისთვის ნაგულისხმევი ON DELETE (NO ACTION)
CREATE TABLE bookings (
    id          SERIAL        PRIMARY KEY,
    guest_id    INTEGER       NOT NULL REFERENCES guests (id),
    room_number VARCHAR(10)   NOT NULL REFERENCES rooms (number),
    check_in    DATE          NOT NULL,
    check_out   DATE          NOT NULL,
    status      VARCHAR(20)   NOT NULL DEFAULT 'confirmed'
                CHECK (status IN ('confirmed', 'cancelled', 'completed')),
    CHECK (check_out > check_in)
);

-- კითხვა (1.4): რომელ ON DELETE ავირჩიოთ bookings.guest_id-სთვის?
-- ნაგულისხმევი (NO ACTION). CASCADE სტუმრის წაშლისას ჯავშნებსაც წაშლიდა —
-- ისტორია დაიკარგებოდა. SET NULL აქ არ გამოდგება: guest_id NOT NULL-ია და
-- ჯავშანი სტუმრის გარეშე აზრს კარგავს. ამიტომ ჯერ ჯავშანი უნდა წაიშალოს,
-- შემდეგ სტუმარი (იხ. ნაწილი 4.4).

-- ===== ნაწილი 2 — მონაცემების შეტანა =====
-- ჯერ ვნახავთ, რომელ სახელს რომელი id აქვს
SELECT id, name FROM room_types ORDER BY id;
SELECT number FROM rooms ORDER BY number;
SELECT id, first_name, last_name FROM guests ORDER BY id;

-- 2.1 room_types (თითო ცხრილი — ერთი INSERT)
INSERT INTO room_types (name, capacity, price_per_night) VALUES
    ('სტანდარტული', 2, 120.00),
    ('დელუქსი',     2, 180.00),
    ('საოჯახო',     4, 250.00),
    ('ლუქსი',       2, 400.00);

-- 2.2 rooms — room_type_id: 1=სტანდარტული, 2=დელუქსი, 3=საოჯახო
INSERT INTO rooms (number, floor, room_type_id) VALUES
    ('101', 1, 1),
    ('102', 1, 1),
    ('201', 2, 2),
    ('202', 2, 3),
    ('301', 3, 3);

-- 2.3 guests — Anna-ს ტელეფონი NULL-ია („—“)
INSERT INTO guests (first_name, last_name, email, phone, country) VALUES
    ('ნიკა',   'ბერიძე',        'nika@mail.ge',   '599111222', 'საქართველო'),
    ('Anna',   'Schmidt',       'anna@mail.de',   NULL,        'გერმანია'),
    ('მარიამ', 'კვარაცხელია',   'mariam@mail.ge', '577222333', 'საქართველო'),
    ('Omar',   'Haddad',        'omar@mail.jo',   '962790001', 'იორდანია'),
    ('თამარ',  'ლომიძე',        'tamar@mail.ge',  '555444333', 'საქართველო');

-- 2.4 bookings — guest_id: 1=ნიკა, 2=Anna, 3=მარიამ, 4=Omar; status ნაგულისხმევი არ გამოვიყენოთ
INSERT INTO bookings (guest_id, room_number, check_in, check_out, status) VALUES
    (1, '101', '2026-12-01', '2026-12-04', 'completed'),
    (2, '201', '2026-12-10', '2026-12-15', 'confirmed'),
    (3, '202', '2026-12-20', '2026-12-23', 'confirmed'),
    (1, '301', '2026-12-24', '2026-12-28', 'confirmed'),
    (4, '101', '2026-12-18', '2026-12-20', 'cancelled');

-- ===== ნაწილი 3 — ინფორმაციის წამოღება JOIN-ებით =====
-- 3.1 ოთახები ტიპით (2 ცხრილი)
SELECT r.number, r.floor, rt.name AS room_type, rt.capacity, rt.price_per_night
FROM rooms AS r
JOIN room_types AS rt ON rt.id = r.room_type_id
ORDER BY r.number;

-- 3.2 ყველა ჯავშანი (4 ცხრილი)
SELECT b.id,
       g.first_name || ' ' || g.last_name AS guest,
       b.room_number,
       rt.name AS room_type,
       b.check_in,
       b.check_out,
       b.status
FROM bookings AS b
JOIN guests     AS g  ON g.id  = b.guest_id
JOIN rooms      AS r  ON r.number = b.room_number
JOIN room_types AS rt ON rt.id = r.room_type_id
ORDER BY b.check_in;

-- 3.3 ოთახის ღირებულება გაუქმებულების გარეშე (მწკრივის დონეზე არითმეტიკა)
SELECT b.id,
       g.first_name || ' ' || g.last_name AS guest,
       b.check_out - b.check_in AS nights,
       rt.price_per_night,
       (b.check_out - b.check_in) * rt.price_per_night AS room_cost
FROM bookings AS b
JOIN guests     AS g  ON g.id  = b.guest_id
JOIN rooms      AS r  ON r.number = b.room_number
JOIN room_types AS rt ON rt.id = r.room_type_id
WHERE b.status <> 'cancelled'
ORDER BY b.id;

-- 3.4 ერთი სტუმრის ჯავშნები — ფილტრი ელფოსტით
SELECT b.id, b.room_number, rt.name AS room_type, b.check_in, b.check_out, b.status
FROM bookings AS b
JOIN guests     AS g  ON g.id  = b.guest_id
JOIN rooms      AS r  ON r.number = b.room_number
JOIN room_types AS rt ON rt.id = r.room_type_id
WHERE g.email = 'nika@mail.ge'
ORDER BY b.id;

-- 3.5 ა) სტუმრები ჯავშნის გარეშე → LEFT JOIN + IS NULL
SELECT g.first_name, g.last_name
FROM guests AS g
LEFT JOIN bookings AS b ON b.guest_id = g.id
WHERE b.id IS NULL;

-- 3.5 ბ) ოთახები, რომლებიც არასდროს დაჯავშნულა
SELECT r.number
FROM rooms AS r
LEFT JOIN bookings AS b ON b.room_number = r.number
WHERE b.id IS NULL;

-- 3.5 გ) ოთახის ტიპები, რომლებსაც ოთახი არ აქვთ
SELECT rt.name
FROM room_types AS rt
LEFT JOIN rooms AS r ON r.room_type_id = rt.id
WHERE r.number IS NULL;

-- 3.6 ოთახების დატვირთვა — ყველა ოთახი, ჯავშნის გარეშეც
SELECT r.number,
       rt.name AS room_type,
       g.last_name,
       b.check_in,
       b.status
FROM rooms AS r
JOIN room_types AS rt ON rt.id = r.room_type_id
LEFT JOIN bookings AS b ON b.room_number = r.number
LEFT JOIN guests AS g ON g.id = b.guest_id
ORDER BY r.number, b.check_in;

-- ===== ნაწილი 4 — ახალი ინფორმაცია და მთლიანობა =====
-- 4.1 ახალი ჯავშანი: თამარ ლომიძე (guest_id=5), ოთახი 102; status არ მივუთითებთ
INSERT INTO bookings (guest_id, room_number, check_in, check_out)
VALUES (5, '102', '2027-01-05', '2027-01-08')
RETURNING id, status;

-- 4.2 ახალი ჯავშანი JOIN-ით (როგორც 3.3)
SELECT b.id,
       g.first_name || ' ' || g.last_name AS guest,
       b.room_number,
       rt.name AS room_type,
       (b.check_out - b.check_in) * rt.price_per_night AS room_cost
FROM bookings AS b
JOIN guests     AS g  ON g.id  = b.guest_id
JOIN rooms      AS r  ON r.number = b.room_number
JOIN room_types AS rt ON rt.id = r.room_type_id
WHERE b.id = 6;

-- 4.3 ბაზა გვიცავს — ყოველი ბრძანება შეცდომას აბრუნებს:
-- ა) FK: სტუმარი id=99 არ არსებობს guests-ში
INSERT INTO bookings (guest_id, room_number, check_in, check_out)
VALUES (99, '101', '2027-02-01', '2027-02-03');
-- ბ) FK: ოთახი '999' არ არსებობს rooms-ში
INSERT INTO bookings (guest_id, room_number, check_in, check_out)
VALUES (1, '999', '2027-02-01', '2027-02-03');
-- გ) CHECK: check_out უნდა იყოს check_in-ზე გვიან
INSERT INTO bookings (guest_id, room_number, check_in, check_out)
VALUES (1, '101', '2027-02-05', '2027-02-01');
-- დ) CHECK: status მხოლოდ confirmed / cancelled / completed
INSERT INTO bookings (guest_id, room_number, check_in, check_out, status)
VALUES (1, '101', '2027-02-01', '2027-02-03', 'pending');
-- ე) FK (NO ACTION): „სტანდარტულს“ ეკუთვნის ოთახები 101 და 102 — ვერ წაიშლება
DELETE FROM room_types WHERE name = 'სტანდარტული';
-- ვ) FK (NO ACTION): Omar-ს ჯერ კიდევ აქვს ჯავშანი id=5 — ვერ წაიშლება
DELETE FROM guests WHERE first_name = 'Omar' AND last_name = 'Haddad';

-- 4.4 წაშლის რიგი: ჯერ შვილი (ერთადერთი ჯავშანი), შემდეგ მშობელი
DELETE FROM bookings WHERE id = 5 RETURNING id, status;
DELETE FROM guests WHERE first_name = 'Omar' AND last_name = 'Haddad'
RETURNING first_name, last_name;
-- ახლა გამოვიდა: Omar-ზე მითითებული ჯავშანი აღარ არსებობს, ამიტომ
-- NO ACTION აღარ ბლოკავს — ისტორია არ იშლება უნებურად.

-- 4.5 ერთი UPDATE: დელუქსის ფასი 200.00 — შეიცვალა 1 მწკრივი
UPDATE room_types SET price_per_night = 200.00 WHERE name = 'დელუქსი';
-- ხელახლა 3.3: ჯავშან 2-ის ღირებულება ავტომატურად 1000.00 გახდა
-- (5 ღამე × 200.00) — ფასი ერთ ადგილას ინახება და JOIN-ით იკითხება.
-- ნაწილი 0-ის ბრტყელ ფურცელში დელუქსი საერთოდ არ ჩანს → 0 ადგილას;
-- სტანდარტულის ფასის შეცვლა კი 2 ადგილას მოგვიწევდა (ჯავშნები 1 და 5).
SELECT b.id,
       g.first_name || ' ' || g.last_name AS guest,
       b.check_out - b.check_in AS nights,
       rt.price_per_night,
       (b.check_out - b.check_in) * rt.price_per_night AS room_cost
FROM bookings AS b
JOIN guests     AS g  ON g.id  = b.guest_id
JOIN rooms      AS r  ON r.number = b.room_number
JOIN room_types AS rt ON rt.id = r.room_type_id
WHERE b.status <> 'cancelled'
ORDER BY b.id;

-- 4.6 „ლუქსი“ წაიშალა, „სტანდარტული“ — არა
DELETE FROM room_types WHERE name = 'ლუქსი' RETURNING name;
-- ლუქსს არც ერთი ოთახი არ ეკუთვნის → მასზე FK არ მიუთითებს → წაშლა დასაშვებია.
-- სტანდარტულს ეკუთვნის 101 და 102 → rooms.room_type_id FK ბლოკავს (NO ACTION).
