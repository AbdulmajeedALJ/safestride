#!/usr/bin/env python3
"""Build the SafeStride site from one source file.

    safestride.html  ->  index.html (English)  +  ar.html (Arabic, right-to-left)

Edit safestride.html, then run:  python3 build.py
Every English string the Arabic page needs is in AR_* below. The build stops if a
string is not found, so a changed sentence in the source is never left untranslated.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "safestride.html"

HEAD = """<!doctype html>
<html lang="{lang}"{dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>html{{color-scheme:light dark}}body{{margin:0}}[hidden]{{display:none!important}}</style>
"""

# ---------------------------------------------------------------- Arabic copy
# Exact replacements that need surrounding markup to tell apart identical words.
AR_RAW = {
    "<dt>Profile</dt>": "<dt>السماكة</dt>",
    '<a class="lang-link" href="ar.html" lang="ar" hreflang="ar">العربية</a>':
        '<a class="lang-link" href="index.html" lang="en" hreflang="en">English</a>',
}

# Whole text nodes (as written in the source, entities included).
AR_TEXT = {
    # header and hero
    "About": "من نحن",
    "Product": "المنتج",
    "How it works": "آلية العمل",
    "Demo": "التجربة",
    "Technology": "التقنية",
    "Meet the team": "تعرّف على الفريق",
    "Smart insoles &middot; Ankle band &middot; App": "نعل ذكي &middot; سوار الكاحل &middot; تطبيق",
    "Steadier steps.": "خطوات أكثر ثباتًا.",
    "Faster help.": "ومساعدة أسرع.",
    "SafeStride turns a pair of pressure-sensing insoles and a light ankle band into a quiet safety net. It reads how you walk, warns you when your balance slips, and raises an alert within 2 seconds of a fall so the people you trust can respond.":
        "يحوّل SafeStride زوجًا من النعال الذكية المزوّدة بحساسات الضغط وسوارًا خفيفًا للكاحل إلى شبكة أمان هادئة. يقرأ طريقة مشيك، وينبّهك عندما يختلّ توازنك، ويُطلق تنبيهًا خلال ثانيتين من السقوط ليتمكّن من تثق بهم من الاستجابة.",
    "Explore SafeStride": "اكتشف SafeStride",
    "pressure points across both feet": "نقطة ضغط في كلتا القدمين",
    "100&nbsp;Hz": "100&nbsp;هرتز",
    "sensing, timed within &plusmn;2&nbsp;ms": "قراءة في الثانية بدقة توقيت &plusmn;2&nbsp;ملي ثانية",
    "&le;&nbsp;2&nbsp;s": "ثانيتان",
    "from a detected fall to an alert in the app": "كحدٍّ أقصى من رصد السقوط حتى وصول التنبيه إلى التطبيق",
    "cameras or microphones": "كاميرا أو ميكروفون",
    # why
    "Why SafeStride": "لماذا SafeStride",
    "Falls are the second leading cause of accidental injury deaths worldwide. When someone falls alone, the hardest part is often the wait for help. SafeStride is built to shorten that wait.":
        "السقوط هو السبب الثاني للوفيات الناجمة عن الإصابات غير المتعمدة حول العالم. وعندما يسقط شخص وهو وحيد، يكون أصعب ما في الأمر غالبًا انتظار المساعدة. صُمّم SafeStride ليختصر هذا الانتظار.",
    "Source: World Health Organization, Falls fact sheet": "المصدر: منظمة الصحة العالمية، صحيفة وقائع السقوط",
    "people die from falls worldwide every year. Adults over 60 suffer the most fatal falls.":
        "شخص يتوفّون سنويًا حول العالم بسبب السقوط، ويتعرّض من تجاوزوا الستين لأكثر حالات السقوط المميتة.",
    "37.3M": "37.3 مليون",
    "falls each year are serious enough to need medical attention.": "حالة سقوط سنويًا خطيرة بما يكفي لتستدعي رعاية طبية.",
    "Who it's for": "لمن صُمّم",
    "Older adults": "كبار السن",
    "Parkinson's disease": "مرض باركنسون",
    "Diabetic neuropathy": "اعتلال الأعصاب السكري",
    "Balance conditions": "اضطرابات التوازن",
    "Families &amp; caregivers": "العائلات ومقدّمو الرعاية",
    # mission
    "Our mission": "رسالتنا",
    "To enhance the safety and independence of people with impaired balance through AI-powered smart insoles, real-time fall-risk monitoring and early warnings.":
        "تعزيز سلامة الأشخاص الذين يعانون من ضعف التوازن واستقلاليتهم، من خلال نعال ذكية مدعومة بالذكاء الاصطناعي، ومراقبة فورية لخطر السقوط، وإنذارات مبكرة.",
    "Our vision": "رؤيتنا",
    "To become a leading smart wearable for fall prevention and proactive healthcare, enabling safer and more independent lives.":
        "أن نكون حلًا رائدًا في الأجهزة الذكية القابلة للارتداء للوقاية من السقوط والرعاية الصحية الاستباقية، بما يتيح حياة أكثر أمانًا واستقلالية.",
    # inside
    "Inside SafeStride": "من داخل SafeStride",
    "Engineered layer by layer.": "مُصمَّم طبقةً تلو الأخرى.",
    "Scroll through the parts that turn an ordinary insole into a balance sensor.": "مرّر لاستكشاف الأجزاء التي تحوّل النعل العادي إلى حسّاس للتوازن.",
    "Overview": "نظرة عامة",
    "The system": "النظام",
    "Three parts. One system.": "ثلاثة أجزاء. نظام واحد.",
    "Two smart insoles and an ankle band work together on your body, then hand off to the SafeStride app on your phone.":
        "يعمل نعلان ذكيان وسوار للكاحل معًا على جسمك، ثم يسلّمان البيانات إلى تطبيق SafeStride على هاتفك.",
    "Insole": "النعل",
    "Designed for all-day wear.": "مصمَّم للارتداء طوال اليوم.",
    "No rigid part rises more than 6 mm inside the insole, and insulation and strain relief keep the electronics away from your foot.":
        "لا يتجاوز ارتفاع أي جزء صلب داخل النعل 6 مم، كما يُبقي العزل وتخفيف الشدّ الإلكترونيات بعيدةً عن قدمك.",
    "Sensor layer": "طبقة الحساسات",
    "Eight pressure points per foot.": "ثماني نقاط ضغط لكل قدم.",
    "Sensors under the big toe, the ball of the foot, the midfoot and the heel track how your weight rolls through every step and how it shifts between your feet.":
        "تتتبّع الحساسات الموزّعة تحت إبهام القدم ومقدّمتها ومنتصفها والكعب كيف ينتقل وزنك مع كل خطوة، وكيف يتوزّع بين قدميك.",
    "Wiring": "التوصيلات",
    "Every channel stays in order.": "كل قناة في مكانها.",
    "Each sensor has a fixed position and channel, so the firmware always knows which part of your foot it is reading. Flexible printed traces carry every channel to the electronics module and bend with the insole as you walk.":
        "لكل حساس موضع وقناة ثابتان، لذا يعرف البرنامج الثابت دائمًا أي جزء من قدمك يقرأ. وتنقل مسارات مطبوعة مرنة كل قناة إلى وحدة الإلكترونيات، وتنثني مع النعل أثناء المشي.",
    "Electronics module": "وحدة الإلكترونيات",
    "A full sensing lab, built into the arch.": "مختبر استشعار متكامل داخل قوس القدم.",
    "Signal amplifiers, a Bluetooth controller, a protected Li-Po battery and USB-C charging. Each insole is sampled 100 times a second.":
        "مضخّمات إشارة، ووحدة تحكم بالبلوتوث، وبطارية ليثيوم بوليمر محمية، وشحن عبر USB-C. ويُقرأ كل نعل 100 مرة في الثانية.",
    "Ankle band": "سوار الكاحل",
    "The brain sits at the ankle.": "العقل المدبّر عند الكاحل.",
    "The band adds a 6-axis motion sensor, a vibration motor and its own processor, and runs SafeStride's fall model on the device itself. When your walking turns unsteady, it vibrates to warn you right away.":
        "يضيف السوار حساس حركة سداسي المحاور ومحرّك اهتزاز ومعالجًا خاصًا به، ويشغّل نموذج SafeStride لرصد السقوط على الجهاز نفسه. وعندما تصبح مشيتك غير مستقرة، يهتز فورًا لتنبيهك.",
    # how it works
    "From a step to a safety net in four moves.": "من الخطوة إلى شبكة الأمان في أربع مراحل.",
    "Detection happens on your body first. Your phone and the cloud handle the people side.":
        "يحدث الرصد على جسمك أولًا، بينما يتولّى هاتفك والسحابة التواصل مع الأشخاص.",
    "Sense": "الاستشعار",
    "Each insole measures pressure at 8 points while the ankle band tracks motion in 6 axes. Pressure is sampled 100 times a second.":
        "يقيس كل نعل الضغط في 8 نقاط، بينما يتتبّع سوار الكاحل الحركة على 6 محاور. ويُقاس الضغط 100 مرة في الثانية.",
    "Understand": "التحليل",
    "The band combines the signals and runs a compact AI model on the device. Nothing goes to the cloud for analysis.":
        "يدمج السوار الإشارات ويشغّل نموذج ذكاء اصطناعي مدمجًا على الجهاز نفسه، ولا يُرسَل أي شيء إلى السحابة لتحليله.",
    "Warn": "الإنذار",
    "If your walking turns unsteady, the band vibrates right away, and a fall is confirmed on the band itself. No phone or internet needed.":
        "إذا أصبحت مشيتك غير مستقرة يهتز السوار فورًا، ويُؤكَّد السقوط على السوار نفسه، دون الحاجة إلى هاتف أو إنترنت.",
    "Alert": "التنبيه",
    "The app raises an alert within 2 seconds of detection, then the cloud notifies your supporters. Tap \"I'm OK\" to let them know you're fine.":
        "يُطلق التطبيق تنبيهًا خلال ثانيتين من الرصد، ثم تُبلغ السحابة داعميك. اضغط «أنا بخير» لطمأنتهم.",
    "Ready for dropouts.": "جاهز لانقطاع الاتصال.",
    "If the connection to your phone drops, the ankle band holds the last 30 seconds of sensor data in its own memory.":
        "إذا انقطع الاتصال بهاتفك، يحتفظ سوار الكاحل بآخر 30 ثانية من بيانات الحساسات في ذاكرته.",
    # demo
    "Live demo": "تجربة حيّة",
    "See a step the way SafeStride does.": "شاهد الخطوة كما يراها SafeStride.",
    "Switch between a steady walk, an unsteady walk and a fall to see how the insoles, the band and the app respond.":
        "بدّل بين المشي الثابت والمشي غير المستقر والسقوط لترى كيف تستجيب النعال والسوار والتطبيق.",
    "Steady walk": "مشي ثابت",
    "Unsteady": "غير مستقر",
    "Fall": "سقوط",
    "Simulated data": "بيانات محاكاة",
    "LEFT": "اليسرى",
    "RIGHT": "اليمنى",
    "Steady walking": "مشي ثابت",
    "Cadence": "إيقاع الخطى",
    "steps/min": "خطوة/دقيقة",
    "Stability": "الثبات",
    "Left / right": "يسار / يمين",
    "Band": "السوار",
    "Monitoring": "يراقب",
    "Ankle motion &middot; acceleration": "حركة الكاحل &middot; التسارع",
    "Ankle band is quiet. Walking looks normal.": "سوار الكاحل هادئ، والمشي يبدو طبيعيًا.",
    "Good morning, Ahmed": "صباح الخير، أحمد",
    "Ankle band connected &middot; 86%": "سوار الكاحل متصل &middot; 86%",
    "Unsteady walking": "مشي غير مستقر",
    "Your band vibrated as a warning. Slow down and hold something stable.": "اهتز سوارك للتنبيه. خفّف سرعتك وأمسك بشيء ثابت.",
    "Stability index": "مؤشر الثبات",
    "Steady": "ثابت",
    "Balance": "التوازن",
    "Left 49%": "يسار 49%",
    "Right 51%": "يمين 51%",
    "Falls this week": "حالات السقوط هذا الأسبوع",
    "Last 7 days": "آخر 7 أيام",
    "Home": "الرئيسية",
    "History": "السجل",
    "Profile": "ملفي",
    "Fall detected": "تم رصد سقوط",
    "Your supporters have been alerted. Tap \"I'm OK\" to let them know you're fine.": "تم تنبيه داعميك. اضغط «أنا بخير» لطمأنتهم.",
    "I'm OK": "أنا بخير",
    "Get help now": "اطلب المساعدة الآن",
    "Sent to 2 supporters": "أُرسل إلى داعمَين",
    "Live status.": "الحالة المباشرة.",
    "Stability, balance and band battery at a glance.": "الثبات والتوازن وبطارية السوار في لمحة.",
    "History.": "السجل.",
    "7-day and 30-day views of how you've been walking.": "عرض لمشيك خلال آخر 7 أيام و30 يومًا.",
    "Supporters.": "الداعمون.",
    "Invite family or caregivers with a one-time code.": "ادعُ العائلة أو مقدّمي الرعاية برمز لمرة واحدة.",
    "English and Arabic.": "العربية والإنجليزية.",
    "iOS and Android, light and dark themes.": "على iOS وأندرويد، بالوضعين الفاتح والداكن.",
    # compare
    "Why the feet": "لماذا القدمان",
    "Balance starts under your feet.": "التوازن يبدأ من تحت قدميك.",
    "Manual alarms need a button press. Watches see the wrist. Cameras stop at the door. SafeStride measures where balance actually happens.":
        "أجهزة الإنذار اليدوية تحتاج إلى ضغطة زر، والساعات لا ترى إلا المعصم، والكاميرات تتوقف عند باب الغرفة. أما SafeStride فيقيس التوازن حيث يحدث فعلًا.",
    "Capability": "الميزة",
    "Manual alarm": "إنذار يدوي",
    "Smartwatch": "ساعة ذكية",
    "Room cameras": "كاميرات الغرف",
    "Detects a fall without a button press": "يرصد السقوط دون ضغط زر",
    "No": "لا",
    "Yes": "نعم",
    "Measures pressure and balance under both feet": "يقيس الضغط والتوازن تحت القدمين",
    "Works anywhere you walk": "يعمل أينما مشيت",
    "Monitors without cameras": "يراقب دون كاميرات",
    # privacy
    "Privacy and security": "الخصوصية والأمان",
    "Designed to know how you walk, and nothing more.": "مصمَّم ليعرف كيف تمشي، ولا شيء أكثر.",
    "No cameras. No microphones.": "لا كاميرات. لا ميكروفونات.",
    "SafeStride only senses pressure and motion. It never sees or hears your home.": "يستشعر SafeStride الضغط والحركة فقط، ولا يرى منزلك ولا يسمعه.",
    "Analysis stays on the band.": "التحليل يبقى على السوار.",
    "The fall model runs on the ankle band's own processor. The cloud keeps summaries and alerts, not a continuous raw sensor stream.":
        "يعمل نموذج رصد السقوط على معالج سوار الكاحل نفسه، وتحتفظ السحابة بالملخصات والتنبيهات فقط، لا ببثّ مستمر لبيانات الحساسات الخام.",
    "You choose who's alerted.": "أنت تختار من يُنبَّه.",
    "Supporters join with an invitation code from your app. Remove someone and their access ends.":
        "ينضم الداعمون برمز دعوة من تطبيقك، وعند إزالة أي شخص ينتهي وصوله.",
    "Checked on every request.": "تحقّق مع كل طلب.",
    "The server verifies each request against the signed-in account, so your data stays tied to you and the people you approve.":
        "يتحقق الخادم من كل طلب مقابل الحساب المسجَّل دخوله، لتبقى بياناتك مرتبطة بك وبمن توافق عليهم.",
    "Designed with reference to": "صُمّم استنادًا إلى",
    "Saudi PDPL": "نظام حماية البيانات الشخصية السعودي",
    # lab
    "From the lab": "من المختبر",
    "Built, wired and tested on the bench.": "صُنع ووُصّل واختُبر في المختبر.",
    "Every subsystem was built and verified on the bench before final integration into the shoe.":
        "بُني كل نظام فرعي وتم التحقق منه في المختبر قبل دمجه النهائي في الحذاء.",
    "Sensing board": "لوحة الاستشعار",
    "Eight pressure sensors wired to amplifier circuits and a microcontroller, used to verify every channel's response.":
        "ثمانية حساسات ضغط موصولة بدوائر تضخيم ومتحكّم دقيق، للتحقق من استجابة كل قناة.",
    "Multi-node bench": "منصة متعددة الوحدات",
    "Two insole boards and an ankle-side node, set up to test the Bluetooth links between the parts.":
        "لوحتا نعل ووحدة على جانب الكاحل، جُهّزت لاختبار روابط البلوتوث بين الأجزاء.",
    "Power build": "وحدة الطاقة",
    "Protected Li-Po cells with USB-C charging, checked for stable supply and safe temperatures under load.":
        "خلايا ليثيوم بوليمر محمية مع شحن عبر USB-C، فُحصت لضمان ثبات التغذية وأمان درجات الحرارة تحت الحمل.",
    # performance
    "Performance": "الأداء",
    "Fast, light and always on.": "سريع، خفيف، ويعمل دائمًا.",
    "Every number below comes from the complete system working together: both insoles, the ankle band and the app.":
        "كل رقم أدناه مأخوذ من النظام الكامل وهو يعمل كوحدة واحدة: النعلان وسوار الكاحل والتطبيق.",
    "4 ms": "4 ملي ثانية",
    "AI analysis on the ankle band, per window": "زمن تحليل الذكاء الاصطناعي على سوار الكاحل لكل نافذة بيانات",
    "100 Hz": "100 هرتز",
    "Pressure sampling, with timing held within &plusmn;2 ms": "معدل قياس الضغط، بدقة توقيت &plusmn;2 ملي ثانية",
    "&le; 2 s": "ثانيتان",
    "From a detected fall to an alert in the app": "كحدٍّ أقصى من رصد السقوط حتى وصول التنبيه إلى التطبيق",
    "24 h": "24 ساعة",
    "Battery life on a single charge": "عمر البطارية بشحنة واحدة",
    "&le; 5 s": "5 ثوانٍ",
    "To reconnect a dropped insole, with no re-pairing": "كحدٍّ أقصى لإعادة اتصال النعل المنقطع دون إعادة إقران",
    "30 s": "30 ثانية",
    "Of sensor data kept on the band if your phone disconnects": "من بيانات الحساسات تُحفظ على السوار إذا انقطع اتصال هاتفك",
    "6 mm": "6 مم",
    "Maximum height of the electronics inside the insole": "أقصى ارتفاع للإلكترونيات داخل النعل",
    "Testers rated it comfortable after 8 hours of wear": "مختبِرين قيّموه مريحًا بعد 8 ساعات من الارتداء",
    # technology
    "What's inside.": "ما بداخله.",
    "Insoles": "النعال",
    "Left and right pair. 8 pressure sensors each, 16 in total, at the big toe, forefoot, midfoot and heel.":
        "زوج أيمن وأيسر، في كل منهما 8 حساسات ضغط (16 حساسًا إجمالًا) عند إبهام القدم ومقدّمتها ومنتصفها والكعب.",
    "6-axis motion sensor (3-axis acceleration and 3-axis rotation), vibration motor for warnings and on-device processor.":
        "حساس حركة سداسي المحاور (تسارع ودوران على ثلاثة محاور لكل منهما)، ومحرّك اهتزاز للتنبيهات، ومعالج مدمج.",
    "Sensing rate": "معدل الاستشعار",
    "100 samples per second with timing jitter within &plusmn;2 ms.": "100 قراءة في الثانية بتذبذب توقيت لا يتجاوز &plusmn;2 ملي ثانية.",
    "On-device AI": "ذكاء اصطناعي على الجهاز",
    "8-bit quantized neural network running on the ankle band, about 4 ms per analysis window.":
        "شبكة عصبية مضغوطة بدقة 8 بت تعمل على سوار الكاحل، بزمن يقارب 4 ملي ثانية لكل نافذة تحليل.",
    "Wireless": "الاتصال اللاسلكي",
    "Bluetooth Low Energy. Both insoles stream to the band at the same time and reconnect within 5 seconds without re-pairing. The band connects to your phone.":
        "بلوتوث منخفض الطاقة. يرسل النعلان البيانات إلى السوار في الوقت نفسه ويعيدان الاتصال خلال 5 ثوانٍ دون إعادة إقران، ويتصل السوار بهاتفك.",
    "Offline memory": "الذاكرة دون اتصال",
    "30 seconds of sensor data held on the band during a connection dropout.": "30 ثانية من بيانات الحساسات تُحفظ على السوار أثناء انقطاع الاتصال.",
    "Power": "الطاقة",
    "Rechargeable Li-Po with protection circuit and USB-C charging. 24 hours or more per charge.":
        "بطارية ليثيوم بوليمر قابلة لإعادة الشحن مع دائرة حماية وشحن عبر USB-C، تدوم 24 ساعة أو أكثر بالشحنة الواحدة.",
    "Rigid parts no thicker than 6 mm inside the insole.": "لا تتجاوز سماكة الأجزاء الصلبة داخل النعل 6 مم.",
    "Alerts": "التنبيهات",
    "Delivered to the app within 2 seconds of detection, then pushed to every supporter you add.":
        "تصل إلى التطبيق خلال ثانيتين من الرصد، ثم تُرسَل إلى كل داعم تضيفه.",
    "30 days of session summaries, each loaded in under 2 seconds.": "ملخصات جلسات لمدة 30 يومًا، يُحمَّل كل منها في أقل من ثانيتين.",
    "Live dashboard": "اللوحة المباشرة",
    "The app refreshes live status at least once per second.": "يحدّث التطبيق الحالة المباشرة مرة واحدة في الثانية على الأقل.",
    "App": "التطبيق",
    "iOS and Android. English and Arabic. Light and dark themes.": "iOS وأندرويد. العربية والإنجليزية. الوضعان الفاتح والداكن.",
    "Cloud": "السحابة",
    "FastAPI services on Google Cloud with Firestore, Firebase Cloud Messaging and Terraform-managed infrastructure.":
        "خدمات FastAPI على Google Cloud مع Firestore وFirebase Cloud Messaging، وبنية تحتية تُدار عبر Terraform.",
    "Privacy": "الخصوصية",
    "No cameras. No microphones. Pressure and motion only.": "لا كاميرات ولا ميكروفونات. الضغط والحركة فقط.",
    # goals
    "Strategic goals": "الأهداف الاستراتيجية",
    "What we are building toward.": "ما نعمل على تحقيقه.",
    "Five goals guide every decision we make, from the sensors we choose to the alerts we send.":
        "خمسة أهداف توجّه كل قرار نتخذه، من الحساسات التي نختارها إلى التنبيهات التي نرسلها.",
    "Early warnings": "الإنذار المبكر",
    "Detect rising fall risk and warn users before a fall happens.": "رصد ارتفاع خطر السقوط وتنبيه المستخدمين قبل وقوعه.",
    "Emergency alerts": "تنبيهات الطوارئ",
    "Detect falls and get timely alerts to the people who can help.": "رصد السقوط وإيصال التنبيهات في الوقت المناسب إلى من يستطيع المساعدة.",
    "Personalized AI": "ذكاء اصطناعي مخصّص",
    "Learn each person's normal walk and monitor gait against it.": "التعرّف على نمط المشي الطبيعي لكل شخص ومراقبة مشيته على أساسه.",
    "Activity and health": "النشاط والصحة",
    "Track physical activity, step count and heart rate in one place.": "متابعة النشاط البدني وعدد الخطوات ومعدل ضربات القلب في مكان واحد.",
    "Comfort and ease": "الراحة وسهولة الاستخدام",
    "A wearable that is comfortable, reliable and simple to use every day.": "جهاز قابل للارتداء مريح وموثوق وسهل الاستخدام كل يوم.",
    # future
    "Looking ahead": "نظرة إلى المستقبل",
    "Protecting feet, not just steps.": "نحمي القدمين، لا الخطوات فحسب.",
    "People with diabetic peripheral neuropathy can lose feeling in their feet, so a pressure sore can go unnoticed until it becomes an ulcer. Our next goal is an early-warning system for diabetic foot ulcers, built on the pressure patterns SafeStride already reads under every step.":
        "قد يفقد المصابون باعتلال الأعصاب الطرفية السكري الإحساس في أقدامهم، فتمرّ نقاط الضغط المتهيّجة دون ملاحظة حتى تتحوّل إلى قرحة. هدفنا التالي نظام إنذار مبكر لقرح القدم السكرية، مبني على أنماط الضغط التي يقرأها SafeStride بالفعل تحت كل خطوة.",
    "Spot areas of the foot that carry sustained high pressure.": "تحديد مناطق القدم التي تتعرّض لضغط مرتفع ومستمر.",
    "Follow how each person's pressure pattern changes over time.": "متابعة تغيّر نمط الضغط لدى كل شخص مع مرور الوقت.",
    "Alert the wearer and their care team before skin breaks down.": "تنبيه المستخدم وفريق رعايته قبل تضرّر الجلد.",
    "High pressure": "ضغط مرتفع",
    "Elevated": "ضغط متزايد",
    "Normal": "طبيعي",
    # values
    "Core values": "قيمنا الجوهرية",
    "What we stand for.": "ما نؤمن به.",
    "Safety": "السلامة",
    "The wearer's health and protection come first in every design decision.": "صحة المستخدم وحمايته أولًا في كل قرار تصميم.",
    "Innovation": "الابتكار",
    "We bring AI and smart wearable technology to everyday walking.": "نوظّف الذكاء الاصطناعي وتقنيات الأجهزة الذكية القابلة للارتداء في المشي اليومي.",
    "Reliability": "الموثوقية",
    "Monitoring and alerts that people can depend on, day and night.": "مراقبة وتنبيهات يمكن الاعتماد عليها ليلًا ونهارًا.",
    "Accessibility": "سهولة الوصول",
    "Comfortable, easy-to-use technology for every age and ability.": "تقنية مريحة وسهلة الاستخدام لكل الأعمار والقدرات.",
    "Independence": "الاستقلالية",
    "We help people move with confidence and live on their own terms.": "نساعد الناس على الحركة بثقة والعيش وفق اختيارهم.",
    "Personal and health data stays protected and under the user's control.": "تبقى البيانات الشخصية والصحية محمية وتحت سيطرة المستخدم.",
    # team
    "The team": "الفريق",
    "The people building SafeStride.": "الفريق الذي يبني SafeStride.",
    "Four engineers across electrical, computer and software engineering. Each one owns a layer of the system, from the sensor to the alert.":
        "أربعة مهندسين في الهندسة الكهربائية وهندسة الحاسب وهندسة البرمجيات، يتولّى كل منهم طبقة من النظام، من الحساس حتى التنبيه.",
    "TA": "طغ",
    "Talal Alghamdi": "طلال الغامدي",
    "Hardware Lead": "قائد العتاد",
    "Electrical engineering. Sensing circuits, power, packaging and haptics.": "الهندسة الكهربائية. دوائر الاستشعار، والطاقة، والتغليف، والتنبيه الاهتزازي.",
    "AA": "عم",
    "Abdullah Almasad": "عبدالله المسعد",
    "Embedded Systems Lead": "قائد الأنظمة المدمجة",
    "Computer engineering. Sensor acquisition, timing, Bluetooth and on-device AI.": "هندسة الحاسب. قراءة الحساسات، والتوقيت، والبلوتوث، والذكاء الاصطناعي على الجهاز.",
    "IA": "إع",
    "Ibrahim Alobaid": "إبراهيم العبيد",
    "Cloud &amp; Backend Lead": "قائد السحابة والخوادم",
    "Computer science. Cloud services, sign-in, notifications and the fall-detection model.": "علوم الحاسب. الخدمات السحابية، وتسجيل الدخول، والإشعارات، ونموذج رصد السقوط.",
    "AJ": "عج",
    "Abdulmajeed Aljuhaymi": "عبدالمجيد الجهيمي",
    "Mobile App Lead": "قائد تطبيق الجوال",
    "Computer science. The iOS and Android app: pairing, live status, alerts and the fall-detection model.": "علوم الحاسب. تطبيق iOS وأندرويد: الإقران، والحالة المباشرة، والتنبيهات، ونموذج رصد السقوط.",
    "Designed and engineered in Saudi Arabia": "صُمّم وطُوّر في المملكة العربية السعودية",
    # footer
    "Smart insoles and an ankle band that read how you walk, warn you early and bring help faster.":
        "نعال ذكية وسوار للكاحل تقرأ طريقة مشيك، وتنبّهك مبكرًا، وتوصل إليك المساعدة أسرع.",
    "Watch the showcase video": "شاهد الفيديو التعريفي",
    "Goals": "الأهداف",
    "Values": "القيم",
    "Team": "الفريق",
    "SafeStride does not replace professional medical care or emergency services.": "لا يُغني SafeStride عن الرعاية الطبية المتخصصة أو خدمات الطوارئ.",
}

# Attribute values (alt text, labels, data attributes, meta description).
AR_ATTR = {
    "SafeStride home": "الصفحة الرئيسية لـ SafeStride",
    "SafeStride insole with eight pressure sensors and a built-in electronics module, next to the ankle band opened to show its circuit board, battery and vibration motor.":
        "نعل SafeStride مزوّد بثمانية حساسات ضغط ووحدة إلكترونيات مدمجة، بجانب سوار الكاحل مفتوحًا لإظهار لوحة الدوائر والبطارية ومحرّك الاهتزاز.",
    "SafeStride insole and ankle band.": "نعل SafeStride وسوار الكاحل.",
    "Overview": "نظرة عامة",
    "Insole": "النعل",
    "Sensors": "الحساسات",
    "Wiring": "التوصيلات",
    "Electronics": "الإلكترونيات",
    "Ankle band": "سوار الكاحل",
    "Simulation mode": "وضع المحاكاة",
    "Pressure under the left and right insole": "الضغط تحت النعلين الأيسر والأيمن",
    "An insole with eight wired pressure sensors connected to a green circuit board with amplifier chips and a microcontroller.":
        "نعل مزوّد بثمانية حساسات ضغط موصولة بلوحة دوائر خضراء عليها شرائح تضخيم ومتحكّم دقيق.",
    "Two pressure-sensing circuit boards and a breadboarded node on a bench, connected for Bluetooth testing.":
        "لوحتا استشعار ضغط ووحدة على لوحة تجارب، موصولة لاختبار البلوتوث.",
    "A circuit board with two Li-Po battery cells, a USB-C charging module and pressure sensors attached.":
        "لوحة دوائر عليها خليتا بطارية ليثيوم بوليمر ووحدة شحن USB-C وحساسات ضغط.",
    "Insole pressure map with high-pressure areas under the ball of the foot and the heel":
        "خريطة ضغط النعل مع مناطق ضغط مرتفع تحت مقدّمة القدم والكعب",
    "SafeStride pairs pressure-sensing insoles with a smart ankle band that detects falls on the device and alerts family within seconds.":
        "يجمع SafeStride بين نعال مزوّدة بحساسات الضغط وسوار كاحل ذكي يرصد السقوط على الجهاز وينبّه العائلة خلال ثوانٍ.",
}

# String literals in the page script (the live demo).
AR_JS = {
    "Steady walking": "مشي ثابت",
    "Unsteady walking": "مشي غير مستقر",
    "Monitoring": "يراقب",
    "Vibrating": "يهتز",
    "Steady": "ثابت",
    "Unsteady": "غير مستقر",
    "Alert sent": "أُرسل التنبيه",
    "Fall detected": "تم رصد سقوط",
    "Ankle band is quiet. Walking looks normal.": "سوار الكاحل هادئ، والمشي يبدو طبيعيًا.",
    "The band vibrates to warn the wearer right away. No phone or internet needed.": "يهتز السوار لتنبيه المستخدم فورًا، دون الحاجة إلى هاتف أو إنترنت.",
    "Fall detected on the band. The app raises an alert within 2 seconds, then supporters are notified.":
        "رُصد السقوط على السوار. يُطلق التطبيق تنبيهًا خلال ثانيتين، ثم يُبلَّغ الداعمون.",
    "Your supporters have been alerted. Tap “I'm OK” to let them know you're fine.": "تم تنبيه داعميك. اضغط «أنا بخير» لطمأنتهم.",
    "Sent to 2 supporters": "أُرسل إلى داعمَين",
    "Help is on the way": "المساعدة في الطريق",
    "No response, so your supporters have been asked to check on you.": "لم يصل ردّ، لذا طُلب من داعميك الاطمئنان عليك.",
    "Alert cancelled. Your supporters know you're OK.": "أُلغي التنبيه، وأُبلغ داعموك أنك بخير.",
    "Help requested": "تم طلب المساعدة",
    "Your supporters can see your alert and have been asked to come now.": "يرى داعموك تنبيهك، وطُلب منهم الحضور الآن.",
    "Left ": "يسار ",
    "Right ": "يمين ",
}

# Right-to-left and Arabic type adjustments, added after the page's own styles.
AR_CSS = """<style>
:root {
  --f-display: "IBM Plex Sans Arabic", "Segoe UI", Tahoma, sans-serif;
  --f-body: "IBM Plex Sans Arabic", "Segoe UI", Tahoma, sans-serif;
  --f-mono: "IBM Plex Sans Arabic", "Segoe UI", Tahoma, sans-serif;
}
[dir="rtl"] *, [dir="rtl"] *::before, [dir="rtl"] *::after { letter-spacing: 0 !important; }
[dir="rtl"] body { line-height: 1.75; }
[dir="rtl"] h1, [dir="rtl"] h2, [dir="rtl"] h3, [dir="rtl"] h4 { line-height: 1.3; font-weight: 700; }
[dir="rtl"] .hero h1 { line-height: 1.15; }
[dir="rtl"] .statement-text, [dir="rtl"] .mission-text { line-height: 1.5; font-weight: 700; }
[dir="rtl"] .eyebrow { font-size: 0.9rem; font-weight: 600; }
[dir="rtl"] .how-fill { transform-origin: 100% 50%; }
[dir="rtl"] .compare tbody th, [dir="rtl"] .compare thead th:first-child { text-align: right !important; }
[dir="rtl"] .btn svg { transform: scaleX(-1); }
[dir="rtl"] .video-link { padding: 0 8px 0 20px; }
[dir="rtl"] .hero-pill { padding: 7px 10px 7px 14px; }
[dir="rtl"] .ro b em { margin-left: 0; margin-right: 4px; }
[dir="rtl"] .stage-tag { left: auto; right: 16px; }
[dir="rtl"] .stage-dots { right: auto; left: 16px; }
</style>
"""


def split_page(src):
    """Return (head_part, body_part): everything up to </style>, and the rest."""
    i = src.index("</style>") + len("</style>")
    return src[:i], src[i:]


def build_en(src):
    head, body = split_page(src)
    return HEAD.format(lang="en", dir="") + head + "\n</head>\n<body>\n" + body.lstrip("\n") + "</body>\n</html>\n"


def build_ar(src):
    head, body = split_page(src)
    missing = []

    for old, new in AR_RAW.items():
        if old not in body:
            missing.append(("raw", old))
        body = body.replace(old, new)

    cut = body.index("<script>")
    markup, script = body[:cut], body[cut:]

    for en, ar in AR_TEXT.items():
        pat = re.compile(r"(>\s*)" + re.escape(en) + r"(\s*<)")
        markup, n = pat.subn(lambda m: m.group(1) + ar + m.group(2), markup)
        if n == 0:
            missing.append(("text", en))

    for en, ar in AR_ATTR.items():
        pat = re.compile(r'(\b(?:alt|aria-label|data-tag|content)=")' + re.escape(en) + r'"')
        markup, n1 = pat.subn(lambda m: m.group(1) + ar + '"', markup)
        head, n2 = pat.subn(lambda m: m.group(1) + ar + '"', head)
        if n1 + n2 == 0:
            missing.append(("attr", en))

    for en, ar in AR_JS.items():
        key = '"' + en + '"'
        if key not in script:
            missing.append(("js", en))
        script = script.replace(key, '"' + ar + '"')

    if missing:
        sys.exit("Not found in safestride.html (update build.py):\n" + "\n".join(f"  [{k}] {v}" for k, v in missing))

    head = head.replace('content="SafeStride pairs', 'content="SafeStride pairs')  # meta handled above
    return (HEAD.format(lang="ar", dir=' dir="rtl"') + head + "\n" + AR_CSS + "</head>\n<body>\n"
            + (markup + script).lstrip("\n") + "</body>\n</html>\n")


def leftovers(html):
    """English phrases still visible on the Arabic page (brand and technical names allowed)."""
    allowed = {"SafeStride", "ISO", "IEC", "Bluetooth", "Core", "iOS", "USB-C", "FastAPI", "Google", "Cloud",
               "Firestore", "Firebase", "Messaging", "Terraform", "Li-Po", "AI"}
    body = html[html.index("<body>"):]
    body = body[: body.index("<script>")]
    out = []
    for m in re.finditer(r">([^<]+)<", body):
        words = re.findall(r"[A-Za-z][A-Za-z'\-]+", m.group(1))
        if any(w not in allowed for w in words):
            out.append(m.group(1).strip())
    return out


if __name__ == "__main__":
    src = SRC.read_text(encoding="utf8")
    (HERE / "index.html").write_text(build_en(src), encoding="utf8")
    ar = build_ar(src)
    (HERE / "ar.html").write_text(ar, encoding="utf8")
    left = leftovers(ar)
    print("Built index.html and ar.html")
    if left:
        print("English text left on ar.html:")
        for s in left:
            print("  ", s)
