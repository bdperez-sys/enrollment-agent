#!/usr/bin/env python3
"""
Creates and seeds the enrollment system SQLite database.
Run once to initialize: python seed_db.py
Run again to reset: python seed_db.py --reset
"""

import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "enrollment.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    student_id   TEXT PRIMARY KEY,
    student_name TEXT NOT NULL,
    email        TEXT,
    program      TEXT,
    student_type TEXT DEFAULT 'freshman'
);

CREATE TABLE IF NOT EXISTS milestones (
    student_id     TEXT,
    milestone_name TEXT,
    status         TEXT DEFAULT 'pending',
    PRIMARY KEY (student_id, milestone_name),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

CREATE TABLE IF NOT EXISTS documents (
    doc_id     TEXT PRIMARY KEY,
    student_id TEXT,
    name       TEXT,
    type       TEXT,
    content    TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

CREATE TABLE IF NOT EXISTS brochures (
    brochure_id TEXT PRIMARY KEY,
    name        TEXT,
    keywords    TEXT,
    content     TEXT
);

CREATE TABLE IF NOT EXISTS tuition (
    program              TEXT PRIMARY KEY,
    tuition_per_semester REAL,
    miscellaneous_fees   REAL
);

CREATE TABLE IF NOT EXISTS scholarships (
    name                 TEXT PRIMARY KEY,
    amount_per_semester  REAL,
    min_gpa              TEXT,
    description          TEXT,
    requirements         TEXT
);

CREATE TABLE IF NOT EXISTS deadlines (
    deadline_id TEXT PRIMARY KEY,
    name        TEXT,
    date        TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS email_log (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    to_email     TEXT,
    student_name TEXT,
    subject      TEXT,
    body         TEXT,
    sent_at      TEXT,
    simulated    INTEGER DEFAULT 1
);
"""

STUDENTS = [
    ("STU-2026-001", "Juan dela Cruz",    "juan@email.com",          "BS Computer Science",       "freshman"),
    ("STU-2026-002", "Maria Santos",      "maria@email.com",         "BS Nursing",                "transferee"),
    ("STU-2026-003", "Carlos Reyes",      "carlos@email.com",        "BS Accountancy",            "freshman"),
    ("STU-2026-004", "Ana Reyes",         "ana.reyes@email.com",     "BS Psychology",             "freshman"),
    ("STU-2026-005", "Marco Villanueva",  "marco.v@email.com",       "BS Civil Engineering",      "freshman"),
    ("STU-2026-006", "Jasmine Tan",       "jasmine.tan@email.com",   "BS Information Technology", "transferee"),
    ("STU-2026-007", "Paolo Cruz",        "paolo.cruz@email.com",    "BS Business Administration","freshman"),
    ("STU-2026-008", "Liza Garcia",       "liza.garcia@email.com",   "AB Communication",          "freshman"),
    ("STU-2026-009", "Ryan Mendoza",      "ryan.mendoza@email.com",  "BS Mechanical Engineering", "transferee"),
    ("STU-2026-010", "Sophia Ramos",      "sophia.ramos@email.com",  "BS Education",              "freshman"),
    ("STU-2026-011", "Benedict Ong",      "benedict.ong@email.com",  "BS Electronics Engineering","freshman"),
    ("STU-2026-012", "Patricia Lim",      "patricia.lim@email.com",  "BS Computer Engineering",   "freshman"),
]

ALL_MILESTONES = [
    "documents_submitted", "documents_verified", "entrance_exam_scheduled",
    "entrance_exam_passed", "enrollment_form_submitted", "payment_confirmed",
    "id_released", "enrolled",
]

MILESTONE_DATA = {
    "STU-2026-001": {"documents_submitted": "completed", "entrance_exam_scheduled": "completed"},
    "STU-2026-002": {"documents_submitted": "completed", "documents_verified": "completed",
                     "entrance_exam_scheduled": "completed", "entrance_exam_passed": "completed",
                     "enrollment_form_submitted": "completed"},
    "STU-2026-003": {},
    "STU-2026-004": {"documents_submitted": "completed", "documents_verified": "completed",
                     "entrance_exam_scheduled": "completed", "entrance_exam_passed": "completed"},
    "STU-2026-005": {"documents_submitted": "completed"},
    "STU-2026-006": {m: "completed" for m in ALL_MILESTONES},
    "STU-2026-007": {"documents_submitted": "completed", "documents_verified": "completed",
                     "entrance_exam_scheduled": "completed", "entrance_exam_passed": "completed",
                     "enrollment_form_submitted": "completed", "payment_confirmed": "completed"},
    "STU-2026-008": {},
    "STU-2026-009": {"documents_submitted": "completed", "documents_verified": "completed",
                     "entrance_exam_scheduled": "completed"},
    "STU-2026-010": {m: "completed" for m in ALL_MILESTONES},
    "STU-2026-011": {"documents_submitted": "completed",
                     "entrance_exam_scheduled": "completed", "entrance_exam_passed": "completed"},
    "STU-2026-012": {"documents_submitted": "completed", "documents_verified": "completed",
                     "entrance_exam_scheduled": "completed", "entrance_exam_passed": "completed",
                     "enrollment_form_submitted": "completed"},
}

DOCUMENTS = [
    ("doc-001","STU-2026-001","transcript_juan.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Juan dela Cruz\nSchool: Makati Science High School\nStrand: STEM\nGeneral Weighted Average (GWA): 1.85\nYear Graduated: 2025\nAuthenticated by: Principal Rosa Reyes, LPT\nDate Issued: January 10, 2026"),
    ("doc-002","STU-2026-001","psa_birth_certificate.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Juan dela Cruz\nDate of Birth: March 15, 2007\nPSA Security Paper No.: 2025-BC-001234\nIssued: December 5, 2025\nStatus: Valid"),
    ("doc-003","STU-2026-001","govt_id_philsys.jpg","government_id","PhilSys National ID\nFull Name: Juan dela Cruz\nValidity: Lifetime (no expiry)\nDate Issued: March 2024\nStatus: VALID"),
    ("doc-004","STU-2026-001","good_moral_certificate.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Juan dela Cruz\nSchool: Makati Science High School\nIssued by: Principal Rosa Reyes, LPT, PhD\nDate: January 15, 2026\nSchool Seal: Present"),
    ("doc-010","STU-2026-002","tor_maria.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Maria Santos\nSchool: University of Perpetual Help\nProgram: BS Nursing (Transferee, 2nd Year)\nGeneral Weighted Average (GWA): 1.60\nUnits Completed: 45\nAuthenticated by: Registrar Dr. Ana Gomez\nDate Issued: January 8, 2026"),
    ("doc-011","STU-2026-002","honorable_dismissal.pdf","honorable_dismissal","CERTIFICATE OF HONORABLE DISMISSAL\nStudent: Maria Santos\nFrom: University of Perpetual Help\nNo pending obligations.\nIssued: January 9, 2026"),
    ("doc-012","STU-2026-002","psa_birth_cert_maria.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Maria Santos\nDate of Birth: July 22, 2004\nPSA Security Paper: Present\nIssued: November 2025"),
    ("doc-013","STU-2026-002","philhealth_id_maria.jpg","government_id","PHILHEALTH IDENTIFICATION CARD\nName: Maria Santos\nExpiry Date: December 31, 2023\nSTATUS: EXPIRED"),
    ("doc-014","STU-2026-002","good_moral_maria.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Maria Santos\nSchool: University of Perpetual Help\nIssued: January 10, 2026"),
    ("doc-015","STU-2026-002","medical_cert_maria.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Maria Santos\nDate of Examination: August 15, 2025\nPhysician: Dr. Ramon Cruz, MD\nFindings: Fit for enrollment.\nNote: Issued more than 6 months ago."),
    ("doc-020","STU-2026-004","transcript_ana.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Ana Reyes\nSchool: St. Scholastica's College\nStrand: HUMSS\nGeneral Weighted Average (GWA): 1.50\nYear Graduated: 2025\nAuthenticated by: Registrar Ms. Clara Bautista\nDate Issued: January 12, 2026"),
    ("doc-021","STU-2026-004","psa_birth_ana.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Ana Marie Reyes\nDate of Birth: September 3, 2006\nPSA Security Paper: Present\nIssued: January 5, 2026"),
    ("doc-022","STU-2026-004","drivers_license_ana.jpg","government_id","DRIVER'S LICENSE\nName: Ana Marie Reyes\nExpiry Date: September 3, 2028\nStatus: VALID"),
    ("doc-023","STU-2026-004","good_moral_ana.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Ana Marie Reyes\nSchool: St. Scholastica's College\nIssued: January 20, 2026\nSchool Seal: Present"),
    ("doc-024","STU-2026-004","medical_cert_ana.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Ana Marie Reyes\nDate of Examination: February 10, 2026\nPhysician: Dr. Susan Villanueva, MD\nFindings: Fit for enrollment."),
    ("doc-025","STU-2026-004","id_photos_ana.jpg","photos","2x2 ID PHOTOS\nQuantity: 6 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-026","STU-2026-004","form_138_ana.pdf","form_138","FORM 138 - REPORT CARD\nStudent: Ana Marie Reyes\nGrade 12 Final Average: 95.4\nSigned by Class Adviser\nDate: January 2026"),
    ("doc-030","STU-2026-005","transcript_marco.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Marco Villanueva\nSchool: Ateneo de Manila Senior High\nStrand: STEM\nGeneral Weighted Average (GWA): 2.10\nYear Graduated: 2025\nDate Issued: January 15, 2026"),
    ("doc-031","STU-2026-005","psa_birth_marco.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Marco Luis Villanueva\nDate of Birth: December 1, 2006\nPSA Security Paper: Present\nIssued: December 2025"),
    ("doc-032","STU-2026-005","umid_marco.jpg","government_id","SSS UMID\nName: Marco Luis Villanueva\nExpiry Date: December 2030\nStatus: VALID"),
    ("doc-040","STU-2026-006","tor_jasmine.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Jasmine Tan\nSchool: Far Eastern University\nProgram: BS IT (Transferee, 2nd Year)\nGeneral Weighted Average (GWA): 1.75\nUnits Completed: 42\nDate Issued: January 6, 2026"),
    ("doc-041","STU-2026-006","honorable_dismissal_jasmine.pdf","honorable_dismissal","CERTIFICATE OF HONORABLE DISMISSAL\nStudent: Jasmine Tan\nFrom: Far Eastern University\nNo outstanding obligations.\nIssued: January 7, 2026"),
    ("doc-042","STU-2026-006","psa_jasmine.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Jasmine Mei Tan\nDate of Birth: April 18, 2004\nPSA Security Paper: Present\nIssued: November 2025"),
    ("doc-043","STU-2026-006","passport_jasmine.jpg","government_id","PASSPORT\nName: Jasmine Mei Tan\nPassport No.: P1234567A\nExpiry Date: March 15, 2030\nStatus: VALID"),
    ("doc-044","STU-2026-006","good_moral_jasmine.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Jasmine Tan\nSchool: FEU\nIssued: January 8, 2026"),
    ("doc-045","STU-2026-006","medical_jasmine.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Jasmine Tan\nDate of Examination: January 20, 2026\nPhysician: Dr. Lee, MD\nFindings: Fit for enrollment."),
    ("doc-046","STU-2026-006","photos_jasmine.jpg","photos","2x2 ID Photos\nQuantity: 4 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-050","STU-2026-007","transcript_paolo.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Paolo Cruz\nSchool: De La Salle Zobel Senior High\nStrand: ABM\nGeneral Weighted Average (GWA): 1.95\nYear Graduated: 2025\nDate Issued: January 11, 2026"),
    ("doc-051","STU-2026-007","psa_birth_paolo.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Paolo Miguel Cruz\nDate of Birth: June 5, 2007\nPSA Security Paper: Present\nIssued: December 2025"),
    ("doc-052","STU-2026-007","philsys_paolo.jpg","government_id","PhilSys National ID\nName: Paolo Miguel Cruz\nValidity: Lifetime\nDate Issued: 2024\nStatus: VALID"),
    ("doc-053","STU-2026-007","good_moral_paolo.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Paolo Miguel Cruz\nSchool: De La Salle Zobel\nDate: January 18, 2026"),
    ("doc-054","STU-2026-007","medical_paolo.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Paolo Cruz\nDate of Examination: February 1, 2026\nPhysician: Dr. Jose Reyes, MD\nFindings: Fit for enrollment."),
    ("doc-055","STU-2026-007","photos_paolo.jpg","photos","2x2 ID Photos\nQuantity: 4 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-056","STU-2026-007","form_138_paolo.pdf","form_138","FORM 138\nStudent: Paolo Miguel Cruz\nGrade 12 Final Average: 92.1\nSigned by Class Adviser\nDate: January 2026"),
    ("doc-060","STU-2026-008","id_photo_liza.jpg","photos","2x2 ID Photos\nQuantity: 2 pieces\nBackground: White\nNote: Only 2 photos submitted. Minimum required is 4."),
    ("doc-070","STU-2026-009","tor_ryan.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Ryan Mendoza\nSchool: Mapua University\nProgram: BS Mechanical Engineering (Transferee, 3rd Year)\nGeneral Weighted Average (GWA): 2.00\nUnits Completed: 72\nDate Issued: January 9, 2026"),
    ("doc-071","STU-2026-009","honorable_dismissal_ryan.pdf","honorable_dismissal","CERTIFICATE OF HONORABLE DISMISSAL\nStudent: Ryan Mendoza\nFrom: Mapua University\nNo pending obligations.\nIssued: January 10, 2026"),
    ("doc-072","STU-2026-009","psa_ryan.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Ryan Daniel Mendoza\nDate of Birth: February 28, 2003\nPSA Security Paper: Present\nIssued: October 2025"),
    ("doc-073","STU-2026-009","drivers_license_ryan.jpg","government_id","DRIVER'S LICENSE\nName: Ryan Daniel Mendoza\nExpiry Date: February 2028\nStatus: VALID"),
    ("doc-074","STU-2026-009","good_moral_ryan.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Ryan Mendoza\nSchool: Mapua University\nIssued: January 11, 2026"),
    ("doc-075","STU-2026-009","medical_ryan.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Ryan Mendoza\nDate of Examination: March 1, 2026\nPhysician: Dr. Anna Santos, MD\nFindings: Fit for enrollment."),
    ("doc-076","STU-2026-009","photos_ryan.jpg","photos","2x2 ID Photos\nQuantity: 4 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-080","STU-2026-010","transcript_sophia.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Sophia Ramos\nSchool: PNU Senior High School\nStrand: HUMSS\nGeneral Weighted Average (GWA): 1.65\nYear Graduated: 2025\nDate Issued: January 7, 2026"),
    ("doc-081","STU-2026-010","psa_sophia.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Sophia Marie Ramos\nDate of Birth: January 10, 2007\nPSA Security Paper: Present\nIssued: December 2025"),
    ("doc-082","STU-2026-010","philsys_sophia.jpg","government_id","PhilSys National ID\nName: Sophia Marie Ramos\nValidity: Lifetime\nDate Issued: 2025\nStatus: VALID"),
    ("doc-083","STU-2026-010","good_moral_sophia.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Sophia Marie Ramos\nDate: January 14, 2026"),
    ("doc-084","STU-2026-010","medical_sophia.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Sophia Ramos\nDate of Examination: February 5, 2026\nPhysician: Dr. Luz Navarro, MD\nFindings: Fit for enrollment."),
    ("doc-085","STU-2026-010","photos_sophia.jpg","photos","2x2 ID Photos\nQuantity: 4 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-086","STU-2026-010","form_138_sophia.pdf","form_138","FORM 138\nStudent: Sophia Marie Ramos\nGrade 12 Final Average: 93.8\nSigned by Class Adviser\nDate: January 2026"),
    ("doc-090","STU-2026-011","transcript_benedict.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Benedict Ong\nSchool: Xavier School Senior High\nStrand: STEM\nGeneral Weighted Average (GWA): 1.70\nYear Graduated: 2025\nDate Issued: January 13, 2026"),
    ("doc-091","STU-2026-011","psa_benedict.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Benedict James Ong\nDate of Birth: August 20, 2006\nPSA Security Paper: Present\nIssued: November 2025"),
    ("doc-092","STU-2026-011","passport_benedict.jpg","government_id","PASSPORT\nName: Benedict James Ong\nPassport No.: P9876543B\nExpiry Date: August 2030\nStatus: VALID"),
    ("doc-093","STU-2026-011","good_moral_benedict.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Benedict James Ong\nSchool: Xavier School\nDate: January 22, 2026"),
    ("doc-100","STU-2026-012","transcript_patricia.pdf","transcript","OFFICIAL TRANSCRIPT OF RECORDS\nStudent Name: Patricia Lim\nSchool: Miriam College Senior High\nStrand: STEM\nGeneral Weighted Average (GWA): 1.45\nYear Graduated: 2025\nDate Issued: January 10, 2026"),
    ("doc-101","STU-2026-012","psa_patricia.jpg","birth_certificate","PSA BIRTH CERTIFICATE\nFull Name: Patricia Anne Lim\nDate of Birth: March 30, 2007\nPSA Security Paper: Present\nIssued: January 2026"),
    ("doc-102","STU-2026-012","philsys_patricia.jpg","government_id","PhilSys National ID\nName: Patricia Anne Lim\nValidity: Lifetime\nDate Issued: 2024\nStatus: VALID"),
    ("doc-103","STU-2026-012","good_moral_patricia.pdf","good_moral","CERTIFICATE OF GOOD MORAL CHARACTER\nStudent: Patricia Anne Lim\nSchool: Miriam College\nDate: January 19, 2026"),
    ("doc-104","STU-2026-012","medical_patricia.pdf","medical_certificate","MEDICAL CERTIFICATE\nPatient: Patricia Lim\nDate of Examination: February 14, 2026\nPhysician: Dr. Grace Uy, MD\nFindings: Fit for enrollment."),
    ("doc-105","STU-2026-012","photos_patricia.jpg","photos","2x2 ID Photos\nQuantity: 6 pieces\nBackground: White\nEyeglasses: None"),
    ("doc-106","STU-2026-012","form_138_patricia.pdf","form_138","FORM 138\nStudent: Patricia Anne Lim\nGrade 12 Final Average: 97.2\nSigned by Class Adviser\nDate: January 2026"),
]

BROCHURES = [
    ("brochure-001","College of Computing — Program Guide 2026","computer science,information technology,computing,programming,cs,it,bscs,bsit,software,data,network,ai,web development","COLLEGE OF COMPUTING — PROGRAM GUIDE 2026\n\nBS COMPUTER SCIENCE (BSCS)\nDuration: 4 years (8 semesters)\nFocus: Algorithm design, software engineering, AI, data science, systems programming.\nCareer paths: Software developer, data scientist, AI engineer, systems architect.\nAdmission GWA requirement: 2.00 or better.\n\nBS INFORMATION TECHNOLOGY (BSIT)\nDuration: 4 years (8 semesters)\nFocus: Network administration, database management, web development, IT infrastructure.\nCareer paths: Network administrator, database administrator, IT support, web developer.\nAdmission GWA requirement: 2.25 or better.\n\nKEY DIFFERENCE: BSCS is more theoretical and research-oriented. BSIT is more applied and infrastructure-focused.\n\nBoth programs include an industry internship (OJT) of at least 486 hours in the 4th year."),
    ("brochure-002","College of Engineering — Program Guide 2026","engineering,civil,mechanical,electronics,computer engineering,bsce,bsme,bsece,bscoe,board exam,licensure","COLLEGE OF ENGINEERING — PROGRAM GUIDE 2026\n\nBS CIVIL ENGINEERING (BSCE)\nDuration: 5 years (10 semesters)\nAdmission GWA: 2.00 or better. Board exam: CELE.\n\nBS MECHANICAL ENGINEERING (BSME)\nDuration: 5 years (10 semesters)\nAdmission GWA: 2.00 or better. Board exam: MELE.\n\nBS ELECTRONICS ENGINEERING (BSEcE)\nDuration: 5 years (10 semesters)\nAdmission GWA: 2.00 or better.\n\nBS COMPUTER ENGINEERING (BSCpE)\nDuration: 5 years (10 semesters)\nFocus: Hardware-software integration, embedded systems, IoT.\nAdmission GWA: 2.00 or better."),
    ("brochure-003","Admissions & Application Guide 2026","admission,requirements,application,apply,submit,process,how to,enroll,enrollment,steps,documents needed,where to submit","ADMISSIONS & APPLICATION GUIDE 2026\n\nSTEPS:\n1. Fill out the online application form\n2. Upload required documents to the student portal\n3. Pay the ₱500 non-refundable application fee\n4. Take the University Entrance Examination (UEE)\n5. Wait for results (released within 2 weeks)\n6. If accepted, pay tuition and submit enrollment form\n\nREQUIRED DOCUMENTS (All):\n- Transcript of Records or Form 138\n- PSA Birth Certificate\n- Certificate of Good Moral Character\n- Valid Government-Issued ID\n- 4 pieces 2x2 ID photos (white background)\n- Medical Certificate (within 6 months)\n\nFOR TRANSFEREES (additional):\n- Certificate of Honorable Dismissal\n- Authenticated Transcript with GWA\n\nSubmit at: Registrar's Office, Room 101, Main Building. Mon–Fri, 8AM–5PM."),
    ("brochure-004","Scholarships & Financial Aid Guide 2026","scholarship,financial aid,grant,discount,assistance,free,subsidy,tuition waiver,dean's list,honor,indigent,athlete,varsity","SCHOLARSHIPS & FINANCIAL AID GUIDE 2026\n\nACADEMIC EXCELLENCE AWARD: ₱20,000/sem. Requires GWA 1.50 or better.\nHONOR STUDENT GRANT: ₱10,000/sem. Requires GWA 1.75 or better. Automatic — no application.\nFINANCIAL ASSISTANCE PROGRAM (FAP): ₱8,000/sem. No GPA requirement. Needs Certificate of Indigency.\nATHLETE SCHOLARSHIP: ₱15,000/sem. Must be active varsity member.\nSTUDENT ASSISTANT (WORK STUDY): ₱5,000/sem equivalent. Any student in good standing.\n\nNote: Merit scholarships cannot be stacked. FAP may be combined with one merit scholarship.\nScholarship Office: Room 205, Student Services Building. Deadline: First week of classes."),
    ("brochure-005","College of Business — Program Guide 2026","business,accountancy,accounting,bsba,bsac,bsa,management,finance,marketing,entrepreneurship,cpa,board exam","COLLEGE OF BUSINESS — PROGRAM GUIDE 2026\n\nBS BUSINESS ADMINISTRATION (BSBA)\nDuration: 4 years (8 semesters)\nMajors: Marketing Management, Financial Management, HR Management, Operations Management.\nAdmission GWA: 2.25 or better.\n\nBS ACCOUNTANCY (BSA)\nDuration: 5 years (10 semesters)\nFocus: Financial accounting, auditing, taxation.\nBoard exam: CPA Licensure Examination.\nAdmission GWA: 2.00 or better.\n\nKEY DIFFERENCE: BSBA is a 4-year general business degree with major tracks. BSA is a 5-year specialized program leading to the CPA board exam."),
    ("brochure-006","College of Health Sciences — Program Guide 2026","nursing,nurse,health,medical,bsn,healthcare,hospital,clinical,board exam,nursing licensure","COLLEGE OF HEALTH SCIENCES — PROGRAM GUIDE 2026\n\nBS NURSING (BSN)\nDuration: 4 years (8 semesters)\nFocus: Patient care, clinical nursing, community health, maternal and child health.\nBoard exam: Nurse Licensure Examination (NLE) by PRC.\nAdmission GWA: 2.00 or better.\nClinical Partners: St. Luke's, Manila Doctors, PGH, Ospital ng Makati.\nAverage NLE passing rate: 92% over the past 5 years.\nTransferees accepted up to 2nd year level."),
    ("brochure-007","College of Arts & Sciences — Program Guide 2026","communication,psychology,education,liberal arts,ab,bs psychology,ab communication,teaching,bsed,teacher,board exam,let","COLLEGE OF ARTS & SCIENCES — PROGRAM GUIDE 2026\n\nAB COMMUNICATION\nDuration: 4 years. Majors: Broadcasting, Journalism, PR, Digital Media.\nAdmission GWA: 2.25 or better.\n\nBS PSYCHOLOGY\nDuration: 4 years. Focus: Human behavior, counseling, I-O psychology.\nAdmission GWA: 2.25 or better.\n\nBS EDUCATION (BSEd)\nDuration: 4 years. Majors: English, Math, Science, Filipino, Social Studies.\nBoard exam: Licensure Examination for Teachers (LET).\nAdmission GWA: 2.25 or better."),
    ("brochure-008","Tuition & Fees — Academic Year 2026-2027","tuition,fees,cost,payment,miscellaneous,how much,price,per semester,total cost,downpayment,installment","TUITION & FEES — AY 2026-2027\n\nBS Computer Science: ₱45,000 + ₱3,500 misc = ₱48,500/sem\nBS Information Technology: ₱42,000 + ₱3,500 misc = ₱45,500/sem\nBS Computer Engineering: ₱47,000 + ₱4,000 misc = ₱51,000/sem\nBS Electronics Engineering: ₱47,000 + ₱4,000 misc = ₱51,000/sem\nBS Civil Engineering: ₱48,000 + ₱4,500 misc = ₱52,500/sem\nBS Mechanical Engineering: ₱48,000 + ₱4,500 misc = ₱52,500/sem\nBS Nursing: ₱52,000 + ₱5,000 misc = ₱57,000/sem\nBS Business Administration: ₱38,000 + ₱3,000 misc = ₱41,000/sem\nBS Accountancy: ₱42,000 + ₱3,500 misc = ₱45,500/sem\nAB Communication: ₱35,000 + ₱3,000 misc = ₱38,000/sem\nBS Psychology: ₱36,000 + ₱3,000 misc = ₱39,000/sem\nBS Education: ₱30,000 + ₱2,500 misc = ₱32,500/sem\n\nPAYMENT: Full payment before April 10 = 5% early bird discount.\nInstallment: 50% downpayment, 50% by midterm.\nChannels: University cashier, GCash, BPI, BDO."),
]

TUITION = [
    ("BS Computer Science",        45000, 3500),
    ("BS Information Technology",  42000, 3500),
    ("BS Computer Engineering",    47000, 4000),
    ("BS Electronics Engineering", 47000, 4000),
    ("BS Civil Engineering",       48000, 4500),
    ("BS Mechanical Engineering",  48000, 4500),
    ("BS Business Administration", 38000, 3000),
    ("BS Accountancy",             42000, 3500),
    ("AB Communication",           35000, 3000),
    ("BS Psychology",              36000, 3000),
    ("BS Nursing",                 52000, 5000),
    ("BS Education",               30000, 2500),
]

SCHOLARSHIPS = [
    ("Academic Excellence Award",        20000, "1.50", "For incoming students with outstanding academic performance.", "GWA of 1.50 or better. Submit TOR + application form to Scholarship Office within first week of enrollment."),
    ("Honor Student Grant",              10000, "1.75", "For students on the Dean's List. Awarded automatically.", "GWA of 1.75 or better. Name must appear on the published Dean's List."),
    ("Financial Assistance Program (FAP)", 8000, "-",  "Need-based assistance for financially challenged students.", "No GPA requirement. Submit Certificate of Indigency from barangay or DSWD."),
    ("Athlete Scholarship",              15000, "-",   "For varsity athletes representing the university.", "Must be active varsity member. Requires endorsement from Athletics Director."),
    ("Student Assistant Program (Work Study)", 5000, "-", "Work-study program: service hours in exchange for tuition credit.", "Must be in good standing. Work 4hrs/day, 3 days/week in assigned office."),
]

DEADLINES = [
    ("dl-001", "Document Submission Deadline",        "2026-04-01", "Last day to submit all required application documents."),
    ("dl-002", "University Entrance Examination (UEE)","2026-04-05", "Entrance exam for all applicants. Venue: Main Gymnasium. Bring valid ID."),
    ("dl-003", "Early Bird Payment Deadline",          "2026-04-10", "Pay full tuition before this date for a 5% discount."),
    ("dl-004", "Enrollment Form Submission",           "2026-04-15", "Submit signed enrollment form after payment confirmation."),
    ("dl-005", "Regular Tuition Payment Deadline",     "2026-04-30", "Final deadline for payment. ₱500/day penalty applies after this."),
    ("dl-006", "Scholarship Application Deadline",     "2026-05-05", "Last day to submit scholarship applications for 1st semester."),
    ("dl-007", "Release of UEE Results",               "2026-04-19", "Results posted on student portal and sent via email."),
    ("dl-008", "Start of Classes — First Semester 2026","2026-06-08","First day of classes for AY 2026-2027."),
]


def seed(conn: sqlite3.Connection):
    cur = conn.cursor()

    # Students
    cur.executemany("INSERT OR REPLACE INTO students VALUES (?,?,?,?,?)", STUDENTS)

    # Milestones
    for sid, completed in MILESTONE_DATA.items():
        for m in ALL_MILESTONES:
            status = completed.get(m, "pending")
            cur.execute("INSERT OR REPLACE INTO milestones VALUES (?,?,?)", (sid, m, status))

    # Documents
    cur.executemany("INSERT OR REPLACE INTO documents VALUES (?,?,?,?,?)", DOCUMENTS)

    # Brochures
    cur.executemany("INSERT OR REPLACE INTO brochures VALUES (?,?,?,?)", BROCHURES)

    # Tuition
    cur.executemany("INSERT OR REPLACE INTO tuition VALUES (?,?,?)", TUITION)

    # Scholarships
    cur.executemany("INSERT OR REPLACE INTO scholarships VALUES (?,?,?,?,?)", SCHOLARSHIPS)

    # Deadlines
    cur.executemany("INSERT OR REPLACE INTO deadlines VALUES (?,?,?,?)", DEADLINES)

    conn.commit()
    print(f"Database seeded at: {DB_PATH}")
    print(f"  {len(STUDENTS)} students")
    print(f"  {len(DOCUMENTS)} documents")
    print(f"  {len(BROCHURES)} brochures")
    print(f"  {len(TUITION)} tuition records")
    print(f"  {len(SCHOLARSHIPS)} scholarships")
    print(f"  {len(DEADLINES)} deadlines")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Drop and recreate the database")
    args = parser.parse_args()

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if args.reset and DB_PATH.exists():
        DB_PATH.unlink()
        print("Database reset.")

    conn = sqlite3.connect(str(DB_PATH))
    conn.executescript(SCHEMA)
    seed(conn)
    conn.close()


if __name__ == "__main__":
    main()
