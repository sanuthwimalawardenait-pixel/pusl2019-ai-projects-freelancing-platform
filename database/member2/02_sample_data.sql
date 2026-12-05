INSERT INTO organization (organization_name, industry, website, country, contact_email, registration_date) VALUES
('Nexora AI Labs','Artificial Intelligence','https://nexora-ai.example','Sri Lanka','hello@nexora-ai.example','2026-01-12'),
('Lanka Retail Analytics','Retail Analytics','https://lankaretail.example','Sri Lanka','info@lankaretail.example','2026-01-20'),
('MedVision Health','Healthcare','https://medvision.example','Singapore','contact@medvision.example','2026-02-03'),
('AgriSense Technologies','Agriculture','https://agrisense.example','India','team@agrisense.example','2026-02-15'),
('FinEdge Solutions','Finance','https://finedge.example','United Kingdom','support@finedge.example','2026-03-02'),
('Cloudwave Logistics','Logistics','https://cloudwave.example','Australia','ops@cloudwave.example','2026-03-18'),
('EduBright Academy','Education','https://edubright.example','Sri Lanka','admin@edubright.example','2026-04-05'),
('Orbit Media Group','Media','https://orbitmedia.example','United States','hello@orbitmedia.example','2026-04-22'),
('GreenGrid Energy','Energy','https://greengrid.example','Germany','info@greengrid.example','2026-05-09'),
('Pixelforge Studios','Gaming','https://pixelforge.example','Canada','studio@pixelforge.example','2026-05-30');

INSERT INTO client (first_name,last_name,email,password_hash,phone,country,client_type,organization_id,registration_date,account_status) VALUES
('Amara','Perera','amara.perera@nexora-ai.example','HASH_PLACEHOLDER_01','+94771234501','Sri Lanka','Organization',1,'2026-01-15','Active'),
('Kasun','Fernando','kasun.f@nexora-ai.example','HASH_PLACEHOLDER_02','+94771234502','Sri Lanka','Organization',1,'2026-01-18','Active'),
('Priya','Nair','priya.nair@medvision.example','HASH_PLACEHOLDER_03','+6591234503','Singapore','Organization',3,'2026-02-10','Active'),
('Daniel','Hughes','d.hughes@finedge.example','HASH_PLACEHOLDER_04','+447700900504','United Kingdom','Organization',5,'2026-03-08','Suspended'),
('Sofia','Martins','sofia.m@cloudwave.example','HASH_PLACEHOLDER_05','+61412345505','Australia','Organization',6,'2026-03-25','Active'),
('Nuwan','Silva','nuwan.silva@edubright.example','HASH_PLACEHOLDER_06','+94771234506','Sri Lanka','Organization',7,'2026-04-12','Inactive'),
('Elena','Fischer','elena.fischer@gmail.example','HASH_PLACEHOLDER_07','+4915123456707','Germany','Individual',NULL,'2026-05-02','Active'),
('Omar','Haddad','omar.haddad@outlook.example','HASH_PLACEHOLDER_08','+971501234508','UAE','Individual',NULL,'2026-05-14','Active'),
('Chloe','Tremblay','chloe.t@pixelforge.example','HASH_PLACEHOLDER_09','+14165550109','Canada','Organization',10,'2026-06-01','Active'),
('Ravi','Kumar','ravi.kumar@yahoo.example','HASH_PLACEHOLDER_10','+919876543210','India','Individual',NULL,'2026-06-20','Suspended');