
DROP TABLE IF EXISTS announcements;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS admins;


CREATE TABLE admins (
    id       SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL         
);


CREATE TABLE departments (
    id               SERIAL PRIMARY KEY,
    name             VARCHAR(150) NOT NULL,
    description      TEXT,                  -- description courte (cartes)
    long_description TEXT,                  -- description détaillée
    location         VARCHAR(200),          -- localisation
    phone            VARCHAR(30)            -- numéro de téléphone
);

CREATE TABLE announcements (
    id            SERIAL PRIMARY KEY,
    department_id INTEGER NOT NULL,
    title         VARCHAR(200) NOT NULL,
    summary       VARCHAR(300),
    content       TEXT NOT NULL,
    published_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status        VARCHAR(20) NOT NULL DEFAULT 'draft',


    CONSTRAINT fk_announcements_department
        FOREIGN KEY (department_id)
        REFERENCES departments (id)
        ON DELETE RESTRICT,

 
    CONSTRAINT chk_announcements_status
        CHECK (status IN ('draft', 'published'))
);

CREATE INDEX idx_announcements_status_date
    ON announcements (status, published_at);


INSERT INTO admins (username, password) VALUES
('admin', 'pbkdf2:sha256:1000000$UBoYqwys15Ge4mki$ff7d2ef81e182575737770e73a91039d8d46a1a99c7f3a5fd52e8caec0e4ec61');

INSERT INTO departments (name, description, long_description, location, phone) VALUES
('Département d''Informatique',
 'Formation en programmation, bases de données, réseaux, intelligence artificielle et génie logiciel.',
 'Le département d''Informatique forme des étudiants en Licence et en Master dans les domaines du développement logiciel, des bases de données, des réseaux informatiques et de l''intelligence artificielle. Les étudiants disposent de salles de travaux pratiques équipées et réalisent des projets de fin d''études en lien avec le monde professionnel.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Informatique',
 '024 00 00 01'),

('Département de Génie Électrique',
 'Formation en électrotechnique, automatique, électronique et systèmes de commande.',
 'Le département de Génie Électrique propose des formations en électrotechnique, en automatique, en électronique et en systèmes de commande. Les enseignements associent cours théoriques et travaux pratiques dans des laboratoires spécialisés afin de préparer les étudiants aux métiers de l''industrie et de l''énergie.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Génie Électrique',
 '024 00 00 02'),

('Département de Génie Mécanique',
 'Formation en conception mécanique, fabrication, énergétique et maintenance industrielle.',
 'Le département de Génie Mécanique forme des ingénieurs et des masters dans les domaines de la conception mécanique, de la fabrication, de l''énergétique et de la maintenance industrielle. Des ateliers et des laboratoires permettent aux étudiants de mettre en pratique les connaissances acquises en cours.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Génie Mécanique',
 '024 00 00 03'),

('Département de Génie Civil',
 'Formation en construction, structures, géotechnique et gestion des travaux publics.',
 'Le département de Génie Civil assure des formations en construction, en calcul de structures, en géotechnique et en gestion des travaux publics. Les étudiants sont préparés à travailler dans les bureaux d''études, sur les chantiers et dans les entreprises de réalisation.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Génie Civil',
 '024 00 00 04'),

('Département de Mathématiques',
 'Formation en algèbre, analyse, probabilités, statistiques et mathématiques appliquées.',
 'Le département de Mathématiques dispense des enseignements en algèbre, en analyse, en probabilités, en statistiques et en mathématiques appliquées. Il participe aussi à la formation scientifique de base des étudiants des autres départements de l''université.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Sciences',
 '024 00 00 05'),

('Département de Chimie et Génie des Procédés',
 'Formation en chimie industrielle, procédés, environnement et contrôle qualité.',
 'Le département de Chimie et Génie des Procédés forme des étudiants en chimie industrielle, en procédés, en environnement et en contrôle qualité. Les travaux pratiques en laboratoire occupent une place importante dans le parcours des étudiants.',
 'Campus de l''UMBB, Avenue de l''Indépendance, Boumerdès - Bloc Chimie',
 '024 00 00 06');

INSERT INTO announcements (department_id, title, summary, content, published_at, status) VALUES
(1,
 'Inscriptions en Master 1 Informatique',
 'Ouverture des inscriptions pédagogiques pour le Master 1 Informatique.',
 'Les étudiants admis en Master 1 Informatique sont invités à effectuer leur inscription pédagogique auprès du secrétariat du département avant la fin du mois. Se munir du relevé de notes et de la carte d''étudiant.',
 '2026-11-10 09:00:00', 'published'),

(2,
 'Journée portes ouvertes - Génie Électrique',
 'Le département organise une journée portes ouvertes pour les nouveaux étudiants.',
 'Une journée portes ouvertes est organisée dans les laboratoires du département de Génie Électrique. Au programme : démonstrations, visite des laboratoires et rencontres avec les enseignants.',
 '2026-11-05 10:30:00', 'published'),

(4,
 'Calendrier des examens - Génie Civil',
 'Publication du calendrier des examens du premier semestre.',
 'Le calendrier des examens du premier semestre est disponible. Les étudiants doivent consulter les dates et les salles affichées au niveau du département et se présenter 15 minutes avant le début de chaque épreuve.',
 '2026-10-28 14:00:00', 'published'),

(5,
 'Séminaire de mathématiques appliquées',
 'Un séminaire sur les mathématiques appliquées aura lieu à la salle de conférences.',
 'Le département de Mathématiques organise un séminaire sur les applications des mathématiques en ingénierie et en informatique. La participation est ouverte à tous les étudiants et enseignants.',
 '2026-10-15 11:00:00', 'published'),

(3,
 'Visite pédagogique - Génie Mécanique (à confirmer)',
 'Projet de visite d''une unité industrielle, en attente de validation.',
 'Une visite pédagogique dans une unité industrielle est en cours de préparation pour les étudiants de Génie Mécanique. La date et les modalités seront confirmées prochainement.',
 NULL, 'draft');