# مثال شغال 1: قصة «مملكة القطط» — طريقة ملف البرومبتات (فيديو 100)

من فيديو 100 في الدورة («أسرار الربح من فيديوهات القطط 2»). الطريقة: ملف برومبتات من 3 برومبتات (رابط Google Docs في وصف الفيديو الأصلي — الروابط بتتعطل كتير، فالملف هنا مكتوب من الوصف).

## الفكرة
مملكة قطط كاملة: الملكة على العرش، رئيس الوزراء مع الوزراء، عرض عسكري في الشوارع، مهندس يتابع أعمال البناء، عمال بيشتغلوا، شرطة بتحفظ الأمن، قائد الجيش. فيديو 1–3 دقائق، 9:16، مناسب لـ Shorts.

## البرومبتات الثلاثة (انسخها بالترتيب في ChatGPT — أو DeepSeek أو Qwen)

### برومبت 1 — قالب القصة
```
Define a story template for a cat-kingdom video with these fields:
Title, Summary, Main characters (name + fixed description each).
The kingdom: a queen on the throne, a prime minister with ministers,
a military parade in the streets, an engineer supervising construction,
workers working, police keeping security, an army commander.
Style: 3D Pixar, vertical 9:16.
```

### برومبت 2 — بناء القصة
```
Using the template above, build a 1–3 minute story about the cat kingdom:
the queen on the throne, the prime minister with the ministers,
a military parade in the streets, an engineer supervising construction,
workers working, police keeping security, the army commander.
Split it into scenes in order, one sentence of narration per scene.
```

### برومبت 3 — برومبت لكل لقطة
```
For every scene in the story above, write a detailed English prompt
for one shot, with the fixed description of each character appearing
in it. Keep the same character descriptions word for word in every shot.
```

⚠️ **قبل ما تبعت البرومبت التالت، تأكد إن علامة ✓ ظاهرة في خانة الإدخال** (المقدم أكد عليها).

## وصف شخصية ثابت (مثال — الصقه حرفيًا في كل برومبت مشهد)
```
The Cat Queen: a regal fluffy white cat with a small golden crown,
big blue eyes, wearing a royal purple robe with gold trim.
```
بدّل الوصف ده بأي شخصية، بس **لا تغيّر ولا كلمة فيه بين المشاهد** — أي تغيير هيغيّر شكل الشخصية.

## توليد الصور
- **Leonardo:** Classic Mode + نموذج Phoenix + أي ستايل + تباين High + مقاس 9:16.
- أو **Krea AI:** Generate Images + مقاس 9:16.
- صورة لكل مشهد، بالترتيب.

## التحريك (أوامر حركة قصيرة — مثال)
```
zoom in on the queen
```
- **Pixverse:** ارفع الصورة + اكتب أمر الحركة + Create. سريع لكن جودته أضعف شوية — ممكن تحسينها بـ Upscale بعد الانتهاء.
- **Hailuo AI:** Image to Video + نفس الأمر. الحركة أفضل حسب رأي المقدم.
  - ⚠️ تعليق: النسخة المجانية من Hailuo بقت بطيئة جدًا (معلق: بقت تاخد يوم كامل بعد ما كانت 5 دقائق).

## المونتاج (CapCut)
1. رتّب المقاطع على التايم لاين بالترتيب: الوزراء، المهندس، العمال، الشرطة، قيادة الجيش.
2. أضف موسيقى بسيطة في الخلفية + نص + انتقالات لو حبيت.
3. لو عايز فيديو أطول: أضف مشاهد إضافية.
4. Export: سمّي الفيديو (مثال: «حياة القطط»)، اختر أبعاد Shorts الثابتة حتى 4K، ثم صدّر.

## مشاكل متكررة (من التعليقات)
- **تثبيت شكل الشخصية في كل الصور** — المشكلة الأكثر تكرارًا في السلسلة كلها. الحل: الوصف الثابت حرفيًا + صورة مرجعية في كل توليد.
- Hailuo المجاني بطيء جدًا الآن — جرّب Pixverse كبديل سريع.

## ملاحظة سيف
دي نفس طريقة «ملف البرومبتات» اللي بتشتغل لأي قصة: قالب → قصة → برومبت لكل لقطة. جرّبها على قصة مانسو: بدّل «مملكة القطط» بقاعدة مدينة «In this town…» وشخصية مانسو الثابتة (شعر أصفر swoop، عين شمال خضرا ويمين زرقا، تيشيرت أبيض عليه MANSO صغير على الصدر اليمين) — بس **التوليد نفسه يتعمل بـ Maven Toon** مش بأدوات الفيديو المحظورة، والبرومبتات هنا مصدر أفكار وسيناريو بس.
