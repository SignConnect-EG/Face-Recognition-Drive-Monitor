<div dir="rtl">

<h1 align="center">Face Recognition & Drive Monitor</h1>

<p align="center">
  <b>تطبيق ديسكتوب بيسجّل الوجوه من الكاميرا، ويتعرّف عليها لحظيًا، ويسجّل الحضور، ويشغّل إنذار لما السواق يبطّل يتحرك.</b>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="#التشغيل-السريع">التشغيل السريع</a> ·
  <a href="#المساهمة">المساهمة</a> ·
  <a href="#الشكر">الشكر</a>
</p>

---

المشروع ده بدأ كـ **مشروع مادة Soft Computing** في الكلية. فريق **SignConnect** بينشره مفتوح المصدر عشان الطلبة يقروه ويشغّلوه ويتعلموا منه ويبنوا عليه في مشاريعهم.

**اللي اشتغل على المشروع بشكل أساسي هو [كريم عبدالعزيز](#الشكر).**

## المميزات

| الزرار | بيعمل إيه |
|---|---|
| **Train (Register Face)** | بيسأل عن الاسم، ويفتح الكاميرا، ويحفظ لحد 10 صور للوجه (`c` للتصوير، `q` للإنهاء). بيخزّن الـ encodings في `face_images/<name>_encodings.pkl`. |
| **Detect (Recognize Face)** | بيدوّر على كل الوشوش في الكادر ويقارنها بالمسجلين، ويعرض الاسم ونسبة الثقة، ويكتب كل تعرّف في `attendance_log.txt`. |
| **List Faces** | بيعرض الأشخاص المسجلين وعدد صور كل واحد. |
| **Delete Face** | بيمسح كل صور وبيانات شخص معيّن. |
| **Drive Mode** | بيتابع وش السواق بـ Haar Cascade، ولو الوش متحركش أكتر من 10 بكسل لمدة 5 ثواني بيشغّل `alarm.wav` ويظهر تحذير. |

## التشغيل السريع

> مكتبة `face_recognition` محتاجة **dlib**، ودي محتاجة compiler لـ C++. الأسهل تستخدم Python **3.10 أو 3.11**.

<div dir="ltr">

```bash
git clone https://github.com/SignConnect-EG/Face-Recognition-Drive-Monitor.git
cd Face-Recognition-Drive-Monitor
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python app.py
```

</div>

**تسطيب dlib على ويندوز:** نزّل [CMake](https://cmake.org/download/) و *Desktop development with C++* من [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/). لو فشل، جرّب `pip install dlib-bin` وبعدها `pip install face_recognition --no-deps` و `pip install face_recognition_models`. أو استخدم `conda install -c conda-forge dlib`.

## الفكرة باختصار

- **التعرّف على الوجوه:** كل وش بيتحوّل لـ vector من 128 رقم. لو المسافة بين وشّين أقل من أو تساوي `0.6` يبقوا نفس الشخص، ونسبة الثقة = `(1 − المسافة) × 100`.
- **Drive Mode:** بيستخدم Haar Cascade من OpenCV لأنه أسرع بكتير، وبيقيس الوش اتحرك قد إيه من الفريم اللي فات.

كل الإعدادات (عدد الصور، الـ tolerance، حد الحركة، وقت الإنذار، رقم الكاميرا) موجودة في [`app.py`](app.py). التفاصيل في [الـ README الإنجليزي](README.md#settings-you-can-change).

## الخصوصية

صور الوجوه والـ encodings **بيانات بيومترية**. بتفضل على جهازك في `face_images/`، والـ `.gitignore` بيمنع رفعها هي وملف الحضور. متسجّلش حد من غير موافقته، ومترفعش بياناته أبدًا.

## أفكار للتطوير

- كشف النعاس بحساب Eye Aspect Ratio بدل الاعتماد على حركة الوش بس
- تصغير الفريم قبل التعرّف لزيادة الـ FPS
- تسجيل الحضور في CSV ومرة واحدة لكل شخص
- تشغيل الكاميرا في thread عشان الواجهة متهنّجش
- نافذة إعدادات للـ tolerance والكاميرا

## المساهمة

المساهمات مرحّب بيها جدًا، خصوصًا من الطلبة. اقرا [CONTRIBUTING.md](CONTRIBUTING.md) وافتح issue أو pull request.

## الشكر

- **كريم عبدالعزيز**: المطوّر الأساسي، صمّم وبنى التطبيق.
- **فريق SignConnect**: المراجعة والتوثيق والنشر مفتوح المصدر.

## التواصل

- فريق SignConnect: [info@signconnect.digital](mailto:info@signconnect.digital)
- الموقع: [signconnect.digital](https://signconnect.digital)
- للأسئلة والمشاكل: [افتح issue](../../issues)

## الرخصة

المشروع متاح تحت [رخصة MIT](LICENSE).

</div>
