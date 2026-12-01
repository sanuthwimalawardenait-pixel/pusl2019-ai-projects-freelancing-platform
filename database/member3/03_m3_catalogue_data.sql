-- =====================================================================
-- 03_m3_catalogue_data.sql
-- Sample data for the AI Skills and Services module (Member 3)
-- Run after 03_m3_catalogue_schema.sql and after freelancer rows exist.
-- Money values are in LKR.
-- =====================================================================

USE ai_freelance_platform;

-- ---------------------------------------------------------------------
-- ai_category: the six AI areas named in the brief (1-6) + four more
-- ---------------------------------------------------------------------
INSERT INTO ai_category (category_id, category_name, description, is_active) VALUES
 (1,  'Machine Learning',            'Classical supervised and unsupervised learning, model training and evaluation', 1),
 (2,  'Deep Learning',               'Neural networks such as CNNs, RNNs and transformers', 1),
 (3,  'Natural Language Processing', 'Understanding and generating human language: text classification, chatbots, translation', 1),
 (4,  'Computer Vision',             'Image and video analysis: classification, object detection, OCR', 1),
 (5,  'Generative AI',               'Large language models, prompt engineering, image generation and RAG systems', 1),
 (6,  'Data Analytics',              'Data cleaning, statistics, dashboards and forecasting', 1),
 (7,  'MLOps and Deployment',        'Putting models into production: APIs, containers, monitoring', 1),
 (8,  'Speech and Audio AI',         'Speech-to-text, text-to-speech and audio classification', 1),
 (9,  'Reinforcement Learning',      'Agents that learn by reward: games, robotics, recommendation', 1),
 (10, 'AI Ethics and Governance',    'Bias audits, explainability and responsible AI documentation', 1);

-- ---------------------------------------------------------------------
-- ai_skill: 20 skills spread across all 10 categories
-- skill 20 is deactivated to show the "mark inactive" rule (M3-FR9)
-- ---------------------------------------------------------------------
INSERT INTO ai_skill (skill_id, skill_name, category_id, description, is_active) VALUES
 (1,  'Python for Machine Learning',   1, 'scikit-learn, pandas and NumPy for building ML models', 1),
 (2,  'Regression and Classification', 1, 'Linear/logistic regression, decision trees, random forests, XGBoost', 1),
 (3,  'TensorFlow',                    2, 'Building and training neural networks with TensorFlow/Keras', 1),
 (4,  'PyTorch',                       2, 'Building and training neural networks with PyTorch', 1),
 (5,  'Text Classification',           3, 'Sentiment analysis, spam detection, topic labelling', 1),
 (6,  'Named Entity Recognition',      3, 'Extracting names, places, dates and other entities from text', 1),
 (7,  'Sinhala and Tamil NLP',         3, 'NLP for low-resource Sri Lankan languages', 1),
 (8,  'Image Classification',          4, 'CNN-based labelling of images', 1),
 (9,  'Object Detection',              4, 'YOLO, Faster R-CNN; locating objects in images and video', 1),
 (10, 'OCR',                           4, 'Reading printed and handwritten text from images', 1),
 (11, 'Prompt Engineering',            5, 'Designing reliable prompts and evaluations for LLMs', 1),
 (12, 'Retrieval-Augmented Generation',5, 'Connecting LLMs to company documents with vector search', 1),
 (13, 'LLM Fine-tuning',               5, 'Adapting open models (LoRA, QLoRA) to a specific task', 1),
 (14, 'SQL and Data Wrangling',        6, 'Cleaning, joining and reshaping data for analysis', 1),
 (15, 'Time Series Forecasting',       6, 'ARIMA, Prophet and LSTM models for sales/demand forecasting', 1),
 (16, 'Power BI Dashboards',           6, 'Interactive business dashboards and reports', 1),
 (17, 'Docker and Model APIs',         7, 'Packaging models as REST APIs in containers', 1),
 (18, 'Speech Recognition',            8, 'Speech-to-text with Whisper and similar models', 1),
 (19, 'Bias and Fairness Auditing',   10, 'Measuring and reducing bias in model outputs', 1),
 (20, 'Theano',                        2, 'Legacy deep learning library (no longer maintained)', 0);

-- ---------------------------------------------------------------------
-- ai_service: 14 services; standard_rate is a guide price in LKR
-- service 14 is deactivated
-- ---------------------------------------------------------------------
INSERT INTO ai_service (service_id, service_name, category_id, description, standard_rate, is_active) VALUES
 (1,  'Custom Chatbot Development',      5, 'Customer-support or FAQ chatbot built on an LLM',                   150000.00, 1),
 (2,  'Dataset Annotation',              4, 'Labelling images or text for model training (per 1,000 items)',     25000.00, 1),
 (3,  'Model Fine-tuning',               5, 'Fine-tuning an open-source model on client data',                  200000.00, 1),
 (4,  'Predictive Model Development',    1, 'End-to-end ML model for churn, risk or price prediction',          180000.00, 1),
 (5,  'Image Recognition System',        4, 'Trained image classifier or detector with a simple API',           220000.00, 1),
 (6,  'Sentiment Analysis Pipeline',     3, 'Classifies reviews or social posts as positive/negative/neutral',   120000.00, 1),
 (7,  'Sales Forecasting Report',        6, 'Forecast of future sales with charts and accuracy metrics',          90000.00, 1),
 (8,  'Business Intelligence Dashboard', 6, 'Power BI or Tableau dashboard connected to client data',            80000.00, 1),
 (9,  'Model Deployment as API',         7, 'Wrapping an existing model in a Docker REST API',                  100000.00, 1),
 (10, 'Document Q&A System (RAG)',       5, 'Ask questions over PDFs and internal documents',                   250000.00, 1),
 (11, 'Speech Transcription Service',    8, 'Transcribing audio/video to text (per hour of audio)',               8000.00, 1),
 (12, 'Deep Learning Consultation',      2, 'One-hour expert consultation on a neural network problem',          15000.00, 1),
 (13, 'AI Bias Audit Report',           10, 'Fairness review of a model with a written report',                 130000.00, 1),
 (14, 'Game AI Agent (RL)',              9, 'Reinforcement learning agent for a simple game environment',        175000.00, 0);

-- ---------------------------------------------------------------------
-- freelancer_skill: 36 rows; every active freelancer has 2-5 skills
-- ---------------------------------------------------------------------
INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience) VALUES
 (1, 1,  'Expert',       6),
 (1, 2,  'Expert',       6),
 (1, 15, 'Advanced',     4),
 (1, 14, 'Advanced',     5),
 (2, 5,  'Advanced',     3),
 (2, 6,  'Intermediate', 2),
 (2, 7,  'Expert',       4),
 (2, 11, 'Advanced',     2),
 (3, 8,  'Expert',       5),
 (3, 9,  'Expert',       4),
 (3, 4,  'Advanced',     4),
 (3, 10, 'Intermediate', 2),
 (4, 11, 'Expert',       3),
 (4, 12, 'Expert',       2),
 (4, 13, 'Advanced',     2),
 (4, 1,  'Intermediate', 3),
 (4, 17, 'Intermediate', 1),
 (5, 14, 'Expert',       7),
 (5, 16, 'Expert',       5),
 (5, 15, 'Intermediate', 2),
 (6, 3,  'Advanced',     3),
 (6, 4,  'Advanced',     3),
 (6, 8,  'Intermediate', 2),
 (7, 17, 'Expert',       5),
 (7, 1,  'Advanced',     4),
 (7, 12, 'Intermediate', 1),
 (8, 18, 'Advanced',     3),
 (8, 5,  'Beginner',     1),
 (9, 2,  'Intermediate', 2),
 (9, 14, 'Beginner',     1),
 (10, 19, 'Expert',      4),
 (10, 2,  'Advanced',    3),
 (11, 10, 'Advanced',    3),
 (11, 7,  'Intermediate',2),
 (12, 1,  'Beginner',    0),
 (12, 16, 'Intermediate',1);

-- ---------------------------------------------------------------------
-- freelancer_service: 20 rows; custom_rate in LKR, delivery in days
-- ---------------------------------------------------------------------
INSERT INTO freelancer_service (freelancer_id, service_id, custom_rate, delivery_days) VALUES
 (1, 4,  175000.00, 21),
 (1, 7,   85000.00, 10),
 (2, 6,  110000.00, 14),
 (2, 1,  140000.00, 21),
 (3, 5,  230000.00, 30),
 (3, 2,   22000.00,  5),
 (4, 1,  160000.00, 14),
 (4, 10, 260000.00, 28),
 (4, 3,  210000.00, 21),
 (5, 8,   75000.00,  7),
 (5, 7,   95000.00, 10),
 (6, 12,  12000.00,  1),
 (6, 5,  200000.00, 30),
 (7, 9,   90000.00,  7),
 (7, 4,  170000.00, 25),
 (8, 11,   7500.00,  2),
 (10, 13, 125000.00, 14),
 (11, 2,  20000.00,  4),
 (11, 6, 100000.00, 18),
 (12, 8,  60000.00, 10);
