"""Saudi Arabic professional utterances for NATIVE REVIEW.

Drafted directly in Arabic by an AI assistant, not translated, and not checked by a native speaker.
Kept out of every training export until two reviewers approve a row (see HUMAN_ANNOTATION_GUIDE.md)."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import *
OUT = DS / "review_queue/arabic_drafts"
D = {
 "implicit_request": ["والله الأسبوع هذا مضغوط عندي، ولو أحد يمسك العرض بدالي يكون ممتاز.", "لاحظت إن الـ deck لسه ما فيه أرقام السوق.", "ياليت نشوف نسخة قبل الخميس عشان نلحق نعدل.", "عندي اجتماع ثاني الساعة خمس، فما أدري كيف نسويها.", "الـ API للحين ما ردت علي، وأنت أقرب واحد للفريق."],
 "indirect_refusal": ["الله ييسر، خلني أشوف جدولي وأرد لك.", "الفكرة حلوة، بس يمكن فيه ناس أنسب مني لها.", "إن شاء الله خير، بس هالفترة صعبة شوي.", "ما ودي أوعدك بشي وما أقدر عليه.", "خلها على المرة الجاية بإذن الله."],
 "conditional_commitment": ["أنا معكم إذا كانت الاجتماعات أونلاين.", "موافق، بشرط ما تزيد عن ثمان ساعات بالأسبوع.", "أدخل معكم لو أمسك أنا جزء الـ backend.", "إذا تأكد الموعد قبل الأحد اعتبرني موجود.", "ما عندي مانع، بس لازم آخذ موافقة جهة عملي أول."],
 "clarification_request": ["وش تقصد بالضبط بدوام جزئي؟ كم ساعة يعني؟", "المكافأة للفريق كله ولا لكل شخص؟", "الدور هذا فيه برمجة ولا بس تنسيق؟", "الحضور إلزامي كل يوم ولا يكفي يوم العرض؟", "مين صاحب القرار النهائي في المشروع؟"],
 "ambiguous_goal": ["أبغى شي يفيدني بعد التخرج.", "دبر لي فريق زين.", "أبي فرصة أحسن من اللي عندي.", "شف لي وضع الهاكاثون الجاي.", "رتب الموضوع مع الشباب."],
 "invitation": ["عندنا فريق للهاكاثون وناقصنا أحد شاطر في تحليل البيانات، وش رايك تنضم؟", "شفت مشروعك الأخير وعجبني شغلك، ودنا نتعرف عليك أكثر.", "يسعدنا تشاركنا في المقابلة يوم الثلاثاء إذا يناسبك.", "نحتاج UI designer معنا، وأول من جا في بالي أنت."],
 "counterproposal": ["عشر ساعات كثيرة علي، خلها ست وأنا معك.", "الأحد ما يناسبني، يمديكم الثلاثاء بعد العشاء؟", "أمسك التصميم، لكن الـ testing يمسكه أحد ثاني.", "العرض طيب، بس لو يكون العمل عن بعد أوافق على طول."],
 "code_switch_professional": ["سويت deploy أمس بس طلع error في الـ database.", "عندي خبرة سنتين في الـ machine learning وأغلب شغلي على Python.", "خلصنا الـ prototype وباقي الـ user testing.", "نحتاج نضبط الـ scope قبل لا نبدأ الـ sprint الجاي.", "الـ CV حقي محدث وفيه رابط الـ GitHub."],
 "privacy_or_authority": ["ما أقدر أعطيك رقمه، لكن أوصل له رسالتك.", "هذي معلومة خاصة، اعذرني ما أقدر أشاركها.", "لازم أرجع لصاحب الحساب قبل ما أوافق.", "الراتب الحالي ما أفصح عنه، نتكلم عن المتوقع."],
}


def main():
    rows = [dict(record_id=hid("ar", k, i), language="ar-SA", contains_code_switch=bool(re.search("[A-Za-z]", t)), proposed_intent=k, text=t, status="draft_needs_two_native_reviewers",
                 provenance=custom_prov(f"ar/{k}/{i}", "unassigned", origin="model_generated_example", annotation="proposed_by_model", status="human_review_required", training_eligible=False, exclusion_reason="native_review_pending")) for k, v in D.items() for i, t in enumerate(v)]
    write_jsonl(OUT / "saudi_arabic_drafts.jsonl", rows)
    for who in ("A", "B"):
        with open(OUT / f"review_sheet_reviewer_{who}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f); w.writerow(["record_id", "text", "sounds_native(yes/no)", "dialect(najdi/hijazi/other/msa)", "your_intent_label", "corrected_text", "culturally_appropriate(yes/no)", "comment"])
            for r in rows: w.writerow([r["record_id"], r["text"], *[""] * 6])  # the proposed label is hidden to keep reviews independent
    print("arabic drafts", len(rows))


if __name__ == "__main__":
    main()
