"""Honestly labelled sample documents.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان
Every sample is synthetic demonstration content, marked as a sample in
its title, folder and tags. No real company or person data is included.
"""

SAMPLES = [
    {
        "title": "Sample quarterly sales report",
        "folder": "Samples",
        "tags": ["sample", "sales", "english"],
        "kind": "txt",
        "content": (
            "Sample document. This synthetic report was created for demonstration only.\n\n"
            "Revenue reached SAR 4,250,000 in the second quarter, an excellent increase "
            "of 18% compared with the previous quarter. Customer satisfaction improved to "
            "92% after the support team reduced average response time from nine hours to "
            "three hours. The Riyadh branch delivered the strongest growth, while online "
            "sales grew by 24% and now represent 41% of total revenue.\n\n"
            "Inventory shortages caused a small loss in May, and delivery delays created "
            "several customer complaints. The operations team responded with a new demand "
            "forecasting process, a larger safety stock for fast moving products and a "
            "weekly supplier review meeting. As a result, stock availability improved from "
            "87% to 96% by 30 June 2026.\n\n"
            "The next quarter target is SAR 4,800,000 in revenue with a profit margin of "
            "22%. Management will invest in staff training, a better customer dashboard "
            "and faster warehouse shipping. The main risks are supplier price increases "
            "and slower market demand, so the finance team prepared a careful budget with "
            "a 10% contingency reserve."
        ),
    },
    {
        "title": "نموذج تقرير تجربة العملاء",
        "folder": "Samples",
        "tags": ["sample", "arabic", "تجربة العملاء"],
        "kind": "txt",
        "content": (
            "مستند نموذجي. هذا التقرير تجريبي وتم إعداده للعرض فقط.\n\n"
            "حققت الشركة نمواً ممتازاً في رضا العملاء خلال الربع الثاني، حيث ارتفع مؤشر "
            "الرضا إلى 92% بعد تحسين سرعة الاستجابة وتطوير خدمة الدعم. بلغت الإيرادات "
            "4,250,000 ريال بزيادة قدرها 18% عن الربع السابق، وكانت مبيعات المتجر "
            "الإلكتروني الأقوى نمواً بنسبة 24%.\n\n"
            "واجه فريق العمليات مشكلة نقص المخزون في شهر مايو، وتسبب تأخير التسليم في "
            "عدد من شكاوى العملاء. لذلك طبقت الشركة نظاماً جديداً لتوقع الطلب، وزادت "
            "المخزون الاحتياطي للمنتجات سريعة الحركة، فارتفع توفر المنتجات إلى 96% "
            "بحلول 30 يونيو 2026.\n\n"
            "هدف الربع القادم هو تحقيق إيرادات قدرها 4,800,000 ريال وهامش ربح 22%. "
            "ستستثمر الإدارة في تدريب الموظفين ولوحة متابعة أفضل للعملاء وشحن أسرع من "
            "المستودع. أهم المخاطر هي ارتفاع أسعار الموردين وانخفاض طلب السوق، لذلك "
            "أعد فريق المالية ميزانية دقيقة مع احتياطي طوارئ بنسبة 10%."
        ),
    },
    {
        "title": "Sample product launch meeting notes",
        "folder": "Samples",
        "tags": ["sample", "meeting", "product"],
        "kind": "md",
        "content": (
            "# Sample meeting notes\n\n"
            "Sample document for demonstration only. The product team met on 14 July 2026 "
            "to review the launch plan for the new analytics dashboard. Sara presented "
            "research showing that 68% of customers want faster reports and clearer charts. "
            "The engineering team confirmed that the platform can support 50,000 users with "
            "a response time below two seconds.\n\n"
            "Marketing proposed a launch budget of $35,000, including training webinars, "
            "customer stories and a free trial campaign. The main challenge is the deadline "
            "of 1 September 2026, because payment integration still needs security review. "
            "The team agreed on weekly progress meetings, a shared action plan and a clear "
            "owner for every requirement.\n\n"
            "Decision: launch a limited pilot with 200 customers in August, measure "
            "satisfaction and performance, then open the product to all customers in "
            "September. Success means 30% adoption in the first month and a satisfaction "
            "score above 90%."
        ),
    },
    {
        "title": "Sample monthly sales data",
        "folder": "Samples",
        "tags": ["sample", "csv", "sales"],
        "kind": "csv",
        "content": (
            "month,city,revenue,orders,satisfaction\n"
            "January,Riyadh,820000,4100,88\n"
            "February,Riyadh,905000,4450,90\n"
            "March,Riyadh,990000,4820,91\n"
            "April,Jeddah,640000,3200,87\n"
            "May,Jeddah,705000,3510,89\n"
            "June,Jeddah,760000,3780,92\n"
            "April,Dammam,410000,2050,86\n"
            "May,Dammam,455000,2240,88\n"
            "June,Dammam,502000,2465,90\n"
        ),
    },
    {
        "title": "Sample supplier agreement summary",
        "folder": "Samples",
        "tags": ["sample", "contract", "english"],
        "kind": "txt",
        "content": (
            "Sample document. This is a synthetic agreement summary for demonstration, "
            "not a real contract and not legal advice.\n\n"
            "The supplier will deliver packaging materials to the Riyadh warehouse every "
            "Monday, starting on 3 August 2026. Each delivery must arrive before 10:00 in "
            "the morning and include a quality certificate. The monthly contract value is "
            "SAR 120,000, payable within 30 days of each invoice.\n\n"
            "If a delivery is delayed by more than two working days, the supplier pays a "
            "penalty of 2% of the monthly value. Either party may end the agreement with "
            "60 days written notice. Both parties agreed to protect confidential pricing "
            "data, review performance every quarter and resolve disputes through a friendly "
            "meeting before any formal procedure."
        ),
    },
]
