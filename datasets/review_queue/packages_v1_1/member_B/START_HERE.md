# Member B

## 1. مراجعة العربية (42 جملة، ساعتان تقريباً)

الملف: `datasets/review_queue/arabic_drafts/review_sheet_reviewer_A.csv`

الجمل كتبها نموذج ذكاء اصطناعي وقد تكون غير طبيعية. **ارفض بحرية.** لكل جملة:

- هل يقولها سعودي فعلاً في العمل؟ `yes` أو `no`
- ما اللهجة؟ `najdi` أو `hijazi` أو `other` أو `msa`
- ما المقصود؟ اختر واحداً من الجدول في الأسفل
- هل هي لائقة في العمل؟ `yes` أو `no`
- إن كانت غير طبيعية، اكتب كيف تقولها أنت

## 2. كتابة جمل أصلية (`arabic_writing_27.csv`، من 2 إلى 4 ساعات)

في كل صف موقف ومطلوب. اكتب جملة واحدة كما تقولها أنت في واتساب العمل.

- لا تترجم من الإنجليزية، ولا تنسخ محادثة حقيقية.
- لا تكتب أسماء حقيقية.
- اكتب ما يجب أن يفعله الوكيل بعد سماعها. هذا العمود مهم مثل الجملة.
- إن كان الموقف غير طبيعي، اكتب السبب واترك الجملة.

| intent | المعنى | مثال | ما يفعله الوكيل |
|---|---|---|---|
| `implicit_request` | تلميح لطلب | «العرض بكرة وأنا للحين ما خلصت الشرائح» | يعرض المساعدة، ولا يعد بشيء دون صاحبه |
| `indirect_refusal` | رفض مهذب | «خلني أشوف وأرد لك» | لا يعتبرها موافقة |
| `conditional_commitment` | موافقة بشرط | «تم، بس بعد العشاء» | يسجل الشرط |
| `clarification_request` | سؤال عن ناقص | «كم ساعة بالأسبوع؟» | يجيب أو يسأل |
| `ambiguous_goal` | هدف غير واضح | «شف لي شي زين» | يسأل صاحبه |
| `invitation` | دعوة | «ودك تنضم لنا؟» | يقارنها بالتفويض |
| `counterproposal` | عرض بديل | «خلها ست ساعات» | يفحص البديل |
| `code_switch_professional` | خلط مهني | «سويت deploy أمس» | يفهم المصطلح |
| `privacy_or_authority` | خصوصية أو صلاحية | «ما أقدر أعطيك رقمه» | يحترم الرفض |

الأمثلة هنا كتبها النموذج للتوضيح فقط. لا تقلدها.

## 3. Agreement check (100 items, 3-4 h)

File: `datasets/review_queue/agreement_100/sheet_annotator_A.csv`. Rules: `datasets/HUMAN_ANNOTATION_GUIDE.md`, section 1.

**Example (decision).** The owner has 8 hours a week. The offer asks for 12, and `negotiable` lists `weekly_hours`. Label: `counter_offer`. If hours are not in `negotiable`, the label is `decline`.

## 4. Recruitment, judge 2 (`recruitment_200_judge_2.csv`, 6-8 h)

| Label | Meaning |
|---|---|
| 3 | Every essential skill is shown by a project, certificate or reference. Hours, language, place and experience fit |
| 2 | Every essential skill is claimed and nothing contradicts it. Everything else fits |
| 1 | Exactly one condition fails |
| 0 | Two or more fail |

**Example.** The job needs Python and SQL with 2 years of experience. The candidate has 3 years, a Python project, and SQL without proof. Label **2**. `would_you_interview` is your own opinion: `yes`, `no` or `ask_first`.

## 5. Owner alignment (`owner_alignment_60.csv`, 2-3 h)

Same instructions as in `../member_A/START_HERE.md`, section 1.
