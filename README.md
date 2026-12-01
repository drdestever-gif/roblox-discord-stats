# بوت إحصاءات Roblox إلى Discord

يعرض البوت عدد اللاعبين الحالي، الزيارات الكلية، وعدد مرات إضافة التجربة للمفضّلة. إعداد اللعبة الحالي: Universe ID `10779644574`، والقناة `1577314534111187034`.

## تشغيل محلي

يتطلب Python 3.10 أو أحدث. ملف `.env` يحتوي رمز البوت الجديد محلياً. لا ترسله ولا ترفعه إلى GitHub.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe bot.py
```

اترك نافذة PowerShell مفتوحة ليواصل البوت الاتصال بـ Discord.

## تشغيل مجاني مجدولاً كل 15 دقيقة

أضفت `report_once.py` وملف GitHub Actions في `.github/workflows/roblox-stats.yml`. يشغّل GitHub التقرير كل ربع ساعة ثم ينهي المهمة، لذلك لا يحتاج إلى خادم دائم أو مكتبات إضافية.

1. أنشئ مستودعاً **عاماً** على GitHub وارفع ملفات المشروع. اجعل `.env` و`.venv` مستبعدين؛ ملف `.gitignore` يستبعدهما تلقائياً.
2. في المستودع افتح **Settings → Secrets and variables → Actions → New repository secret**.
3. أضف سراً باسم `DISCORD_TOKEN` وضع فيه رمز البوت الجديد. لا تضفه إلى ملف أو إلى المستودع.
4. افتح تبويب **Actions** وفعّل سير العمل إذا طلب ذلك. استخدم **Roblox stats report → Run workflow** لإرسال تقرير تجريبي.

تشغيل المهام القياسية مجاني للمستودعات العامة. ملفات الكود ستكون مرئية للناس، لكن الرمز يبقى في GitHub Secret. قد يتأخر تشغيل الجدول أو يتوقف بعد فترة خمول طويلة، لذلك هذا حل مجاني غير مضمون بالدقيقة أو بلا متابعة. [تفاصيل التكلفة](https://docs.github.com/en/actions/concepts/billing-and-usage) · [جدولة المهام وحدودها](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

إذا كنت لا تريد أن يكون الكود عاماً، استخدم التشغيل المحلي أو ناقش خيار الاستضافة المدفوعة مع ولي أمرك.