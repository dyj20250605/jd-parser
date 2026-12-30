CREATE TABLE parse_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jd_text TEXT NOT NULL,
    title VARCHAR(255) NOT NULL,
    years_required INT DEFAULT NULL,
    parser_used VARCHAR(20) NOT NULL,
    fallback TINYINT(1) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE jd_skills (
    jd_id INT NOT NULL,
    skill_id INT NOT NULL,
    PRIMARY KEY (jd_id, skill_id),
    FOREIGN KEY (jd_id) REFERENCES parse_records(id),
    FOREIGN KEY (skill_id) REFERENCES skills(id)
);