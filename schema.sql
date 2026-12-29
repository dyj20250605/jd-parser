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