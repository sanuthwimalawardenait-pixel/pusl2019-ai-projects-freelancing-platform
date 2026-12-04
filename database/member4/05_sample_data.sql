USE ai_freelance_platform;

-- Member 4 sample data. Requires client, freelancer, ai_skill and ai_service rows to exist
-- (real ones from Members 1, 2, 3, or test_only/ stand-ins for solo testing).
INSERT INTO Project (client_id, title, description, budget, posted_date, deadline_date, status) VALUES
(1,'Customer-support chatbot using NLP for e-commerce FAQs',      'NLP chatbot for e-commerce FAQ automation.', 2500.00,'2026-11-01','2027-01-15','Open'),
(2,'Image classifier for agricultural pest detection (CV)',      'CNN classifier for pest detection in crops.',4200.00,'2026-11-02','2027-02-20','Open'),
(1,'Sales-forecasting model with time-series Deep Learning',     'LSTM-based sales forecasting.',              3800.00,'2026-11-03','2027-02-10','Open'),
(3,'Generative AI product-description writer for catalogue',     'LLM-based product description generator.',   1800.00,'2026-10-15','2026-12-30','Open'),
(1,'Sentiment analysis pipeline for social-media monitoring',    'Sentiment pipeline for brand monitoring.',   2100.00,'2026-11-05','2027-01-25','Open'),
(2,'Document Q&A system with retrieval-augmented generation',    'RAG system over document corpus.',           5500.00,'2026-11-06','2027-03-01','Open'),
(1,'Anomaly detection on IoT sensor data using unsupervised ML', 'Unsupervised anomaly detection pipeline.',   3200.00,'2026-11-07','2027-02-15','Open'),
(3,'Speech-to-text fine-tuning for local Sri Lankan accents',    'ASR fine-tuning on local accents.',          4700.00,'2026-10-10','2026-12-20','Open'),
(1,'Recommendation engine for online learning platform',         'Personalised course recommendation.',        2900.00,'2026-11-08','2027-02-28','Open'),
(2,'Automated invoice data extraction with OCR + NLP',           'OCR + NLP invoice extraction.',              2400.00,'2026-11-09','2027-01-30','Open'),
(1,'Multilingual chatbot for government service FAQs',           'Multilingual NLP chatbot for govt FAQs.',    3600.00,'2026-11-10','2027-02-05','Open'),
(3,'Computer vision quality-control on manufacturing line',      'CV-based quality inspection on line.',       5100.00,'2026-11-11','2027-03-10','Open'),
(1,'AI-powered resume screening with explainable ranking',       'Resume screening with explainability.',      3300.00,'2026-11-12','2027-02-18','Open'),
(2,'Predictive maintenance for logistics fleet',                 'Predictive maintenance ML model.',           4400.00,'2026-10-20','2027-01-20','Open'),
(3,'Voice assistant for banking customer service',               'Voice assistant for bank customers.',        3900.00,'2026-11-13','2027-02-25','Open');

INSERT INTO Project_Requirement (project_id, skill_id, service_id, minimum_level, notes) VALUES
(1,1,1,'Intermediate','NLP + chatbot'),
(2,2,2,'Advanced','CV + image classification'),
(3,3,3,'Advanced','ML forecasting'),
(4,1,4,'Intermediate','NLP writing'),
(5,1,4,'Intermediate','NLP sentiment'),
(6,1,NULL,'Advanced','RAG needs NLP'),
(7,3,NULL,'Intermediate','unsupervised ML'),
(8,6,NULL,'Advanced','ASR'),
(9,3,3,'Advanced','ML + analytics'),
(10,1,2,'Intermediate','OCR + CV'),
(11,1,1,'Intermediate','multilingual NLP'),
(12,2,2,'Advanced','CV QC'),
(13,1,4,'Intermediate','NLP ranking'),
(14,3,3,'Advanced','predictive maintenance'),
(15,6,1,'Advanced','speech + NLP'),
(1,NULL,1,'Beginner','service-only example'),
(2,NULL,2,'Intermediate','service-only example'),
(5,NULL,4,'Intermediate','service-only example'),
(7,NULL,3,'Intermediate','service-only example'),
(9,NULL,3,'Advanced','service-only example'),
(12,NULL,2,'Advanced','service-only example'),
(14,NULL,3,'Advanced','service-only example');

INSERT INTO Proposal (project_id, freelancer_id, cover_letter, proposed_amount, estimated_days, submitted_date, status) VALUES
(1,1,'I can build this NLP chatbot.','2400.00',45,'2026-11-02','Pending'),
(1,2,'NLP specialist ready.','2500.00',40,'2026-11-03','Pending'),
(1,3,'Chatbot experience.','2450.00',50,'2026-11-03','Pending'),
(2,1,'CV + CNN experience.','4100.00',60,'2026-11-03','Pending'),
(2,2,'Pest detection done before.','4200.00',55,'2026-11-04','Pending'),
(2,3,'Strong CV background.','4300.00',58,'2026-11-04','Pending'),
(3,2,'LSTM forecasting.','3700.00',50,'2026-11-04','Pending'),
(3,4,'Time-series ML.','3800.00',55,'2026-11-05','Pending'),
(4,3,'Gen-AI writer ready.','1700.00',30,'2026-10-16','Pending'),
(5,4,'Sentiment pipeline.','2000.00',40,'2026-11-06','Pending'),
(5,5,'NLP + dashboards.','2100.00',45,'2026-11-06','Pending'),
(6,5,'RAG implementation.','5400.00',70,'2026-11-07','Pending'),
(6,1,'RAG + LLM.','5500.00',65,'2026-11-07','Pending'),
(7,2,'Unsupervised anomaly.','3100.00',45,'2026-11-08','Pending'),
(8,1,'ASR fine-tune exp.','4600.00',60,'2026-10-11','Pending'),
(9,3,'Recommendation engine.','2800.00',50,'2026-11-09','Pending'),
(9,2,'RecSys + ML.','2900.00',48,'2026-11-09','Pending'),
(10,5,'OCR + NLP.','2300.00',35,'2026-11-10','Pending'),
(11,1,'Multilingual NLP.','3500.00',55,'2026-11-11','Pending'),
(11,2,'Govt chatbot exp.','3600.00',50,'2026-11-11','Pending'),
(12,4,'CV QC.','5000.00',65,'2026-11-12','Pending'),
(12,5,'Production CV.','5100.00',60,'2026-11-12','Pending'),
(13,2,'Resume ranking.','3200.00',40,'2026-11-13','Pending'),
(14,1,'Predictive maint.','4300.00',55,'2026-10-21','Pending'),
(14,3,'Fleet ML.','4400.00',50,'2026-10-21','Pending'),
(15,5,'Voice assistant.','3800.00',60,'2026-11-14','Pending');

INSERT INTO Project_Assignment
  (project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date, assignment_status) VALUES
(2, 1, 4, 4100.00,'2026-12-01','2027-02-20','Active'),
(3, 2, 7, 3700.00,'2026-12-05','2027-02-10','Active'),
(4, 3, 9, 1700.00,'2026-11-01','2026-12-30','Active'),
(6, 5,12, 5400.00,'2026-12-10','2027-03-01','Active'),
(8, 1,15, 4600.00,'2026-10-20','2026-12-20','Active'),
(9, 3,16, 2800.00,'2026-12-15','2027-02-28','Active'),
(12,4,21, 5000.00,'2026-12-01','2027-03-10','Active'),
(13,2,23, 3200.00,'2026-12-02','2027-02-18','Active'),
(14,1,24, 4300.00,'2026-11-01','2027-01-20','Active'),
(15,5,26, 3800.00,'2026-12-05','2027-02-25','Active');

UPDATE Project SET status='In Progress' WHERE project_id IN (3, 9, 15);
UPDATE Project SET status='In Progress' WHERE project_id IN (4, 14);
UPDATE Project SET status='Completed'   WHERE project_id IN (4, 14);
UPDATE Project SET status='Cancelled'   WHERE project_id = 8;

UPDATE Project_Assignment SET assignment_status='Completed' WHERE project_id IN (4, 14);
UPDATE Project_Assignment SET assignment_status='Cancelled' WHERE project_id = 8;