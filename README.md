# Super-App Analytics Infrastructure

هذا المشروع يستعرض بنية تحتية متكاملة لجمع بيانات المستخدمين (User Events) من تطبيق شامل (Super-app) وتحويلها إلى لوحات تحكم تحليلية جاهزة (Analytics Ready) باستخدام قواعد بيانات علائقية ومفاهيم مستودعات البيانات الحديثة.

## التقنيات المستخدمة (Tech Stack)
- **Data Modeling**: تصميم قاعدة البيانات بناءً على مخطط النجمة (Star Schema) لتبسيط عمليات الاستعلام التحليلي.
- **ETL Script**: سكريبت Python يقوم بسحب البيانات الخام للـ Events من ملف JSON وإدراجها بذكاء داخل جداول الأبعاد والحقائق بـ PostgreSQL.
- **Containerization**: تم تغليف قاعدة البيانات والـ ETL Worker باستخدام `Docker` و `Docker-compose` لضمان عمل بيئة التطوير بضغطة زر.
- **CI/CD**: إعداد مسار GitHub Actions لمراجعة جودة الكود (Linting) والتحقق من سلامة البناء (Build check) مع كل رفع للكود.

## الفكرة المعمارية (Architecture)

```mermaid
graph TD
    classDef source fill:#f9f,stroke:#333,stroke-width:2px;
    classDef etl fill:#ff9,stroke:#333,stroke-width:2px;
    classDef db fill:#9cf,stroke:#333,stroke-width:2px;

    A[📱 Super-App Services<br/>Ride, Food, Pay, Market]:::source
    B[📄 JSON Logs<br/>Raw User Events]:::source

    A --> B
    B --> C{{⚙️ Python ETL Worker<br/>Extract, Transform, Load}}:::etl

    subgraph PostgreSQL Database
        direction TB
        D[(Dim Users)]:::db
        E[(Dim Services)]:::db
        F[(Dim Time)]:::db
        G[(Fact User Events)]:::db

        G --- D
        G --- E
        G --- F
    end

    C --> PostgreSQL
```

## كيفية التشغيل (How to Run)

بفضل Docker، يمكنك تشغيل هذا المشروع بأوامر بسيطة جداً:

1. **توليد البيانات الوهمية**:
   ```bash
   pip install -r requirements.txt
   python scripts/generate_data.py
   ```
   *سيقوم هذا الأمر بإنشاء ملف `data/raw_events.json` يحتوي على الآلاف من الحركات.*

2. **تشغيل المستودع وتحميل البيانات (ETL)**:
   ```bash
   docker-compose up -d --build
   ```
   *سيبدأ هذا الأمر قاعد بيانات PostgreSQL، ينشئ جداول الـ Star Schema (عبر `db/init.sql`)، ثم يقوم بتشغيل حاوية `etl_worker` التي ستملأ قاعدة البيانات.*

3. **التحقق من البيانات**:
   يمكنك الدخول إلى قاعدة البيانات والقيام باستعلامات تحليلية رائعة:
   ```bash
   docker exec -it analytics_db psql -U postgres -d analytics_db
   ```
   
   **مثال لاستعلام**: إجمالي العوائد (Revenue) لكل خدمة:
   ```sql
   SELECT s.service_name, SUM(f.revenue) as total_revenue, COUNT(f.event_id) as total_events
   FROM analytics.fct_user_events f
   JOIN analytics.dim_services s ON f.service_id = s.service_id
   GROUP BY s.service_name;
   ```
