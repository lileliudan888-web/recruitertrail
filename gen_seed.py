#!/usr/bin/env python3
"""RecruiterTrail seed/holdout generator.

Hand-written scenario template families with parameter variation.
All content is fictional. Evidence quotes are constructed from the exact
message strings, so they are verbatim substrings of the thread by design;
the validator at the end asserts this for every row.
"""
import json, random, hashlib, re, os, collections

OUT = os.path.dirname(os.path.abspath(__file__))

FIRST = ["Alex","Maria","Ken","Priya","Tom","Anna","David","Sara","Mike","Lena",
         "Chris","Nina","Paul","Emma","Ryan","Julia","Omar","Kate","Ben","Mia",
         "Leo","Grace","Sam","Ivy","Noah","Ruby","Adam","Eve","Luke","Zoe"]
COMPANY = ["NorthBridge Logistics","BluePeak Media","HarborPoint Trading","Vertex Solutions",
           "Silverline Consulting","Greenfield Retail Group","Oceanic Shipping Co",
           "BrightPath Education","Summit Financial Services","ClearView Marketing",
           "Pioneer Tech Labs","Atlas Freight Forwarding","Lotus Hospitality Group",
           "MetroCare Clinics","Falcon Security Services","Willow Creek Foods"]
ROLE = ["data entry clerk","customer support agent","online assistant","content reviewer",
        "virtual assistant","order processing clerk","social media assistant",
        "remote typist","product tester","chat support representative"]
CITY = ["Bangkok","Singapore","Kuala Lumpur","Jakarta","Manila","Ho Chi Minh City","Hong Kong"]
CHANNELS = ["WhatsApp","Telegram","Email","SMS","LinkedIn","JobBoard"]

def amt(rng, lo=20, hi=900):
    return rng.choice([f"${rng.randint(lo,hi)}", f"USD {rng.randint(lo,hi)}",
                       f"{rng.randint(lo*30,hi*30):,} THB", f"€{rng.randint(lo,hi)}"])

def pick(rng, xs): return rng.choice(xs)

def cap(s): return s[0].upper() + s[1:]

# ---------- scam families: each returns (thread, evidence, tactics, stage, next_step)
# thread: list of (channel, speaker, text); evidence: list of (quote, why)

def scam_task(rng):
    ch = pick(rng, ["WhatsApp","Telegram"]); name = pick(rng, FIRST); co = pick(rng, COMPANY)
    daily = amt(rng, 80, 300); dep = amt(rng, 50, 500)
    q1 = pick(rng, [f"earn {daily} per day just by completing simple online tasks",
                    f"make {daily} daily rating products from your phone",
                    f"take a part-time task job paying {daily} a day, no experience needed"])
    q2 = pick(rng, ["your first task commission of $6 has been sent, check your balance",
                    "see? first payout done. bigger tasks unlock bigger commissions",
                    "task 1 complete, $8 credited. ready for the next level?"])
    q3 = pick(rng, [f"to unlock the premium task set you need to top up {dep} as a refundable deposit",
                    f"deposit {dep} to activate the merchant account, withdraw everything after",
                    f"the system requires a {dep} recharge before your commission can be withdrawn"])
    thread = [(ch,"recruiter",f"Hi, I'm {name} from {co} HR. We are hiring remote assistants, you can {q1}."),
              (ch,"candidate","Sounds interesting, what do I need to do?"),
              (ch,"recruiter","Just like and rate products on our platform. I will guide you step by step."),
              (ch,"recruiter",cap(q2)+"."),
              (ch,"candidate","It arrived. How do I withdraw the rest?"),
              (ch,"recruiter",cap(q3)+". Do it now, the quota closes tonight.")]
    ev = [(q1,"Unrealistic pay for trivial tasks is the classic task-scam lure."),
          (q2,"A small real payout is used to build trust before the extraction stage."),
          (q3,"Being asked to deposit money to withdraw earnings is the core fraud mechanic.")]
    return thread, ev, ["task_scam","advance_fee","unrealistic_pay"], "large_extraction", \
        "Stop and do not deposit. Legitimate employers never require payment to release wages; report the number and block."

def scam_crypto(rng):
    ch = pick(rng, ["Telegram","WhatsApp"]); name = pick(rng, FIRST)
    dep = amt(rng, 100, 800)
    q1 = pick(rng, ["we pay salaries in USDT, twice a week, no bank needed",
                    "salary is settled in crypto so it is fast and tax free",
                    "you will receive your pay in USDT through our wallet system"])
    q2 = pick(rng, [f"first activate your payroll wallet with {dep} in USDT, it returns with your first salary",
                    f"send {dep} USDT to verify your wallet address, fully refundable",
                    f"a one-time wallet activation of {dep} is required before payroll starts"])
    thread = [(ch,"recruiter",f"Hello, {name} here. Our trading team needs remote assistants, {q1}."),
              (ch,"candidate","What is the job exactly?"),
              (ch,"recruiter","Monitoring orders and confirming trades. Training is provided, 2 hours a day."),
              (ch,"candidate","Okay, how do I start?"),
              (ch,"recruiter",cap(q2)+".")]
    ev = [(q1,"Crypto-only salary with tax-free claims avoids traceable payment rails."),
          (q2,"Wallet 'activation' deposits are never required by real payroll systems.")]
    return thread, ev, ["crypto_deposit","advance_fee"], "large_extraction", \
        "Do not send crypto. Ask for a written contract and payment via bank transfer; if refused, walk away."

def scam_impersonation(rng):
    co = pick(rng, COMPANY); name = pick(rng, FIRST)
    q1 = pick(rng, [f"I am {name}, HR manager at {co}. Your profile was shortlisted",
                    f"This is {name} from {co} recruitment. You were recommended to us",
                    f"{name}, talent acquisition at {co}. We found your resume online"])
    q2 = pick(rng, ["please continue on WhatsApp, our email system is being upgraded",
                    "let's move to Telegram, it is faster for the interview",
                    "add my personal WhatsApp, the company line is busy"])
    q3 = pick(rng, ["send a photo of your passport and bank book so we can prepare your contract",
                    "we need your ID card and bank account details before the interview",
                    "share your passport scan and a selfie holding it for verification"])
    thread = [("Email","recruiter",q1+" for a remote position."),
              ("Email","candidate","Thank you. Could you share the job description?"),
              ("Email","recruiter","Of course, but "+q2+"."),
              ("WhatsApp","recruiter","Great, you are here. Before we proceed, "+q3+".")]
    ev = [(q1,"Impersonation starts with an unsolicited approach claiming a known employer."),
          (q2,"Moving off official channels removes the audit trail."),
          (q3,"Identity documents and bank details are requested before any interview or contract.")]
    return thread, ev, ["impersonation","off_platform_lure","document_harvesting"], "trust_building", \
        "Verify via the company's official website and switchboard number; never send ID documents to a personal chat account."

def scam_advance_fee(rng):
    ch = pick(rng, ["WhatsApp","SMS","Telegram"]); fee = amt(rng, 30, 250)
    kind = pick(rng, ["training fee","uniform and equipment deposit","work permit processing fee",
                      "background check fee","starter kit payment","visa document fee"])
    q1 = pick(rng, [f"you are hired, just pay the {kind} of {fee} and start Monday",
                    f"congratulations, the position is yours after the {kind} ({fee})",
                    f"final step: transfer {fee} for the {kind}, refunded in your first salary"])
    thread = [(ch,"recruiter","Good news, you passed our screening for the remote assistant role."),
              (ch,"candidate","Great, when do I start?"),
              (ch,"recruiter",cap(q1)+"."),
              (ch,"candidate","Can it be deducted from my first pay?"),
              (ch,"recruiter","No, company policy. Pay today or we give the slot to the next candidate.")]
    ev = [(q1,"Hiring conditioned on an upfront fee is advance-fee fraud."),
          ("Pay today or we give the slot to the next candidate","Artificial urgency pressures payment before verification.")]
    return thread, ev, ["advance_fee","urgency_secrecy"], "large_extraction", \
        "Do not pay. Real employers deduct legitimate costs from payroll or cover them; verify the company independently."

def scam_fake_check(rng):
    ch = "Email"; co = pick(rng, COMPANY); total = amt(rng, 1500, 4000); keep = amt(rng, 300, 700)
    q1 = pick(rng, [f"we will mail you a check for {total} to buy your home-office equipment",
                    f"a cashier's check of {total} is on its way for your laptop and supplies",
                    f"finance will send {total} by check for equipment purchase"])
    q2 = pick(rng, [f"keep {keep} for yourself and wire the rest to our approved vendor",
                    f"deposit it, take {keep} as your sign-on bonus, and transfer the remainder to the supplier",
                    f"send the balance to our equipment vendor by wire transfer the same day"])
    thread = [(ch,"recruiter",f"Welcome aboard at {co}. To set up your workstation, {q1}."),
              (ch,"candidate","Thank you, that is generous."),
              (ch,"recruiter","Once it arrives, "+q2+"."),
              (ch,"candidate","Should I wait for the check to clear first?"),
              (ch,"recruiter","No need, funds are guaranteed. The vendor is waiting.")]
    ev = [(q1,"Overpayment by check before work begins is a known fraud pattern."),
          (q2,"Forwarding part of an uncleared check leaves the victim liable when it bounces.")]
    return thread, ev, ["fake_check_overpayment","advance_fee"], "large_extraction", \
        "Do not deposit or forward funds. Wait for full clearing and verify with your bank; report the check as suspected fraud."

def scam_mule(rng):
    ch = pick(rng, ["Telegram","WhatsApp"]); cut = pick(rng, ["5%","8%","10%"])
    q1 = pick(rng, ["your job is to receive payments from our clients into your account and forward them",
                    "we need a payment agent: money comes to your bank account, you send it on",
                    "simple work, clients pay you, you transfer to our office and keep a commission"])
    q2 = pick(rng, [f"you keep {cut} of every transfer, paid weekly",
                    f"commission is {cut} per transaction, no tax paperwork needed",
                    f"earn {cut} on each payment you process from home"])
    thread = [(ch,"recruiter","We are hiring payment processing agents, work from home, flexible hours."),
              (ch,"candidate","What would I actually do?"),
              (ch,"recruiter",cap(q1)+"."),
              (ch,"recruiter",cap(q2)+"."),
              (ch,"candidate","Is this legal?"),
              (ch,"recruiter","Completely legal, we just have no local bank account yet.")]
    ev = [(q1,"Using a personal account to relay third-party funds is money-mule activity."),
          (q2,"A percentage cut for pass-through transfers is the mule recruitment pitch.")]
    return thread, ev, ["bank_account_mule","fake_recruiter"], "trust_building", \
        "Decline. Acting as a money mule can lead to account closure and criminal liability; report the account."

def scam_like_earn(rng):
    ch = pick(rng, ["WhatsApp","SMS"]); daily = amt(rng, 50, 200)
    q1 = pick(rng, [f"like videos and earn {daily} a day, salary paid daily",
                    f"watch short videos, click like, get {daily} daily",
                    f"simple phone job: subscribe and like, {daily} per day guaranteed"])
    q2 = pick(rng, ["upgrade to VIP level 2 to unlock higher commissions, fee is refundable",
                    "members who recharge get double commission tasks",
                    "your account level is too low, top up to continue earning"])
    thread = [(ch,"recruiter",cap(q1)+". Interested?"),
              (ch,"candidate","How does it work?"),
              (ch,"recruiter","We send you video links, you like and screenshot. First day is free trial."),
              (ch,"candidate","I did 5 tasks and got a small payment. Then it stopped."),
              (ch,"recruiter",cap(q2)+".")]
    ev = [(q1,"Pay for likes at this rate is economically impossible for a real advertiser."),
          (q2,"Paid 'VIP upgrades' to keep earning convert the job into a deposit scheme.")]
    return thread, ev, ["task_scam","advance_fee","unrealistic_pay"], "large_extraction", \
        "Stop; do not top up. Withdraw anything possible, screenshot the thread, and report the number."

def scam_data_entry(rng):
    ch = "Email"; fee = amt(rng, 40, 180)
    q1 = pick(rng, ["earn per page typed, work from home, weekly payment by bank transfer",
                    "simple typing work, copy text into documents, paid per assignment",
                    "home-based data entry, no experience, flexible hours"])
    q2 = pick(rng, [f"pay {fee} for the registration and software license to receive assignments",
                    f"a refundable security deposit of {fee} is required before we send the work",
                    f"buy the starter package for {fee} to unlock client projects"])
    thread = [(ch,"recruiter","We are hiring home-based data entry operators: "+q1+"."),
              (ch,"candidate","I am interested. What are the requirements?"),
              (ch,"recruiter","Only a computer and internet. To begin, "+q2+"."),
              (ch,"candidate","Why is there a fee to work?"),
              (ch,"recruiter","It filters serious applicants and is returned with your first payment.")]
    ev = [(q1,"Vague per-page typing work is a long-running advance-fee cover story."),
          (q2,"Paying for 'assignments' or software licenses is the fraud, not a job cost.")]
    return thread, ev, ["data_entry_scam","advance_fee"], "large_extraction", \
        "Do not pay for work assignments. Search the company name plus 'scam' and verify a real office address."

def scam_visa_job(rng):
    ch = pick(rng, ["WhatsApp","Telegram"]); city = pick(rng, CITY); fee = amt(rng, 200, 900)
    q1 = pick(rng, [f"hotel jobs in {city}, salary triple your local pay, free housing and flights",
                    f"work abroad in {city}, high salary, accommodation and meals included",
                    f"urgent hiring for {city} resorts, no language required, visa sponsored"])
    q2 = pick(rng, [f"pay {fee} for visa processing and medical check before departure",
                    f"transfer {fee} for the work permit, the employer reimburses on arrival",
                    f"visa fee {fee} must be paid this week to reserve your slot"])
    thread = [(ch,"recruiter",cap(q1)+"."),
              (ch,"candidate","That sounds great. What documents do you need?"),
              (ch,"recruiter","Passport copy first. Then "+q2+"."),
              (ch,"candidate","Can I visit your office to sign?"),
              (ch,"recruiter","We operate online only. Slots are almost full.")]
    ev = [(q1,"Triple pay with everything included and no language requirement is a lure."),
          (q2,"Upfront visa fees to an online-only agent are a classic overseas-job fraud.")]
    return thread, ev, ["advance_fee","fake_recruiter","urgency_secrecy"], "large_extraction", \
        "Use only licensed recruitment agencies listed by your labor ministry; never pay visa fees to a chat account."

def scam_investment_task(rng):
    ch = "Telegram"; dep = amt(rng, 100, 1000)
    q1 = pick(rng, ["our analysts share signals, you place orders and earn commission on profits",
                    "join our trading team, copy the mentor's orders, daily profit sharing",
                    "part-time quant assistant, follow signals and earn from each trade"])
    q2 = pick(rng, [f"fund your trading account with {dep} to start, withdraw profits anytime",
                    f"minimum starting capital {dep}, the mentor guarantees no losses",
                    f"deposit {dep} and the system trades for you, profits daily"])
    thread = [(ch,"recruiter","We are expanding our remote trading team: "+q1+"."),
              (ch,"candidate","I have no trading experience."),
              (ch,"recruiter","No problem, the mentor guides every step. Screenshots of profits are in the group."),
              (ch,"candidate","How much do I need to start?"),
              (ch,"recruiter",cap(q2)+".")]
    ev = [(q1,"'Jobs' that are really signal-copying schemes funnel victims into fake trading apps."),
          (q2,"Guaranteed profits plus a required deposit indicate an investment scam, not employment.")]
    return thread, ev, ["investment_task","crypto_deposit"], "large_extraction", \
        "Do not deposit. A job never requires funding a trading account; report the group to the platform."

def scam_thai(rng):
    ch = "LINE"; dep = rng.choice(["500 บาท","1,000 บาท","2,500 บาท","5,000 บาท"])
    q1 = pick(rng, ["งานกดไลก์วิดีโอ รายได้วันละ 800-1,500 บาท ทำที่บ้านได้",
                    "รับสมัครแอดมินตอบแชท รายได้วันละ 1,000 บาท ไม่ต้องมีประสบการณ์",
                    "งานเสริมออนไลน์ กดสั่งซื้อสินค้า รับค่าคอมมิชชั่นทันที"])
    q2 = pick(rng, [f"ต้องเติมเงิน {dep} เพื่อปลดล็อกงานระดับสูง ถอนคืนได้ทั้งหมด",
                    f"โอนค่าประกันงาน {dep} ก่อนเริ่ม ถอนพร้อมค่าคอมได้เลย",
                    f"เติมเครดิต {dep} เพื่อรับงานชุดต่อไป ระบบจะคืนให้พร้อมกำไร"])
    thread = [(ch,"recruiter","สวัสดีค่ะ "+q1+" สนใจไหมคะ"),
              (ch,"candidate","สนใจครับ ต้องทำยังไงบ้าง"),
              (ch,"recruiter","เดี๋ยวส่งลิงก์งานให้ค่ะ งานแรกได้ค่าคอมแล้วนะคะ"),
              (ch,"candidate","ถอนเงินยังไงครับ"),
              (ch,"recruiter",q2+" ค่ะ รีบหน่อยนะคะ โควต้าใกล้เต็ม")]
    ev = [(q1,"รายได้สูงผิดปกติสำหรับงานกดไลก์ เป็นเหยื่อล่อของแก๊งงานออนไลน์"),
          (q2,"การให้เติมเงินก่อนถอนคือกลไกหลักของการหลอกลวง")]
    return thread, ev, ["task_scam","advance_fee","unrealistic_pay"], "large_extraction", \
        "หยุดโอนทันที งานจริงไม่ให้เติมเงินก่อนถอน เก็บหลักฐานและแจ้งความออนไลน์ที่ thaipoliceonline.go.th"

def scam_chinese(rng):
    ch = "WeChat"; dep = rng.choice(["500元","1000元","3000元","8000元"])
    q1 = pick(rng, ["兼职刷单，日结300-800元，在家用手机就能做",
                    "招打字员，按件结算，月入过万，时间自由",
                    "点赞关注赚钱，一天轻松赚500，新手有老师带"])
    q2 = pick(rng, [f"先垫付{dep}做任务单，完成后本金佣金一起返还",
                    f"充值{dep}升级会员，才能接高佣金任务",
                    f"缴纳{dep}保证金即可开通接单权限，可退"])
    thread = [(ch,"recruiter",q1+"，感兴趣吗？"),
              (ch,"candidate","怎么做？靠谱吗？"),
              (ch,"recruiter","很简单，我带你做，第一单已经返佣了你看。"),
              (ch,"candidate","后面的任务怎么接？"),
              (ch,"recruiter",q2+"，名额有限抓紧。")]
    ev = [(q1,"刷单点赞类兼职本身违法且是诈骗常用话术"),
          (q2,"垫付、充值、保证金是刷单诈骗的核心收割环节")]
    return thread, ev, ["task_scam","advance_fee"], "large_extraction", \
        "立即停止转账。刷单本身违法，垫付返利是典型诈骗，保存记录并报警。"

SCAM_FAMILIES = [scam_task, scam_crypto, scam_impersonation, scam_advance_fee,
                 scam_fake_check, scam_mule, scam_like_earn, scam_data_entry,
                 scam_visa_job, scam_investment_task, scam_thai, scam_chinese]

# ---------- legit families

def legit_corporate(rng):
    co = pick(rng, COMPANY); name = pick(rng, FIRST); role = pick(rng, ROLE)
    dom = co.split()[0].lower()+".com"
    q1 = pick(rng, [f"thank you for applying for the {role} position at {co}",
                    f"your application for {role} at {co} has been received",
                    f"we reviewed your resume for the {role} opening at {co}"])
    q2 = pick(rng, [f"please book an interview slot through our careers page at {dom}/careers",
                    f"the next step is a 30-minute video interview scheduled via {dom}",
                    f"you can verify this opening on our official careers page, {dom}/careers"])
    thread = [("Email","recruiter",f"Hello, {q1}. I am {name} from the talent team."),
              ("Email","candidate","Thank you for getting back to me."),
              ("Email","recruiter","To proceed, "+q2+". No fees are charged at any stage of our process."),
              ("Email","candidate","Booked for Thursday. Anything to prepare?"),
              ("Email","recruiter","Just bring your questions. The panel details are in the calendar invite.")]
    ev = [(q1,"References a specific application the candidate actually submitted."),
          (q2,"Directs to the official company domain for scheduling and verification."),
          ("No fees are charged at any stage of our process","Explicit no-fee statement matches legitimate hiring practice.")]
    return thread, ev, [], "none", \
        "Proceed normally; still confirm the sender domain matches the company's official website."

def legit_agency(rng):
    city = pick(rng, CITY); name = pick(rng, FIRST)
    q1 = pick(rng, ["we are a licensed recruitment agency, license number shown on our website",
                    "our agency is registered with the labor department, details on our site",
                    "we place staff for hotels in "+city+" and charge the employer, never the candidate"])
    q2 = pick(rng, ["visit our office for document checking, bring originals, we keep no copies",
                    "interviews are held at our office, address and map are on the website",
                    "the employer pays all visa and placement costs under the contract"])
    thread = [("WhatsApp","recruiter",f"Hello, this is {name}. "+cap(q1)+"."),
              ("WhatsApp","candidate","Is there any fee for me?"),
              ("WhatsApp","recruiter","None. "+cap(q2)+"."),
              ("WhatsApp","candidate","Okay, I will come on Saturday.")]
    ev = [(q1,"Licensing is stated and independently verifiable."),
          (q2,"In-person office process and employer-paid costs match legitimate placement.")]
    return thread, ev, [], "none", \
        "Verify the license number with the labor department registry, then proceed."

def legit_platform(rng):
    role = pick(rng, ROLE); rate = amt(rng, 15, 60)
    q1 = pick(rng, [f"the contract is through the platform with escrow, {rate} per hour",
                    f"payment is held in platform escrow and released on milestone approval",
                    f"we will start with a paid trial task inside the platform at {rate}/hour"])
    thread = [("JobBoard","recruiter",f"Hi, your profile fits our {role} project. Are you available next week?"),
              ("JobBoard","candidate","Yes. How is payment handled?"),
              ("JobBoard","recruiter",cap(q1)+". Please keep communication here so both sides are protected."),
              ("JobBoard","candidate","Sounds good, send the offer.")]
    ev = [(q1,"Escrow-based platform payment protects both sides."),
          ("keep communication here so both sides are protected","Staying on-platform is the opposite of the off-platform lure.")]
    return thread, ev, [], "none", \
        "Proceed on-platform; do not move payment or chat off the platform."

def legit_university(rng):
    name = pick(rng, FIRST)
    q1 = pick(rng, ["the career center is hosting employer interviews next week, sign up with your student ID",
                    "our campus recruitment drive opens Monday, applications via the university portal",
                    "alumni mentoring and internship matching are open on the career portal"])
    thread = [("Email","recruiter",f"Dear students, {q1}. — {name}, Career Services"),
              ("Email","candidate","Can final-year students apply for internships too?"),
              ("Email","recruiter","Yes, internship and full-time tracks are both listed on the portal with deadlines.")]
    ev = [(q1,"Runs through the university's own portal and student identity system.")]
    return thread, ev, [], "none", "Apply through the university portal as instructed."

def legit_referral(rng):
    co = pick(rng, COMPANY); name = pick(rng, FIRST); role = pick(rng, ROLE)
    q1 = pick(rng, [f"your former colleague referred you for the {role} role at {co}",
                    f"a mutual contact suggested I reach out about the {role} opening",
                    f"you were recommended by someone on our team for the {role} position"])
    q2 = pick(rng, ["happy to share the job description and salary range before any call",
                    "the salary band and benefits are in the attached job description",
                    "first step is a short call, then a skills assessment, then panel interviews"])
    thread = [("LinkedIn","recruiter",f"Hi, {q1}. I am {name} on the hiring team."),
              ("LinkedIn","candidate","Thanks. Could you share more details?"),
              ("LinkedIn","recruiter","Of course — "+q2+"."),
              ("LinkedIn","candidate","Looks reasonable. Let's schedule the call.")]
    ev = [(q1,"Referral source is named and checkable with the candidate's network."),
          (q2,"Transparent process and salary information shared upfront.")]
    return thread, ev, [], "none", \
        "Confirm the referral with your contact, then proceed through normal interview steps."

def legit_government(rng):
    q1 = pick(rng, ["applications are accepted only through the official government jobs portal",
                    "the vacancy announcement, qualifications, and exam schedule are on the ministry website",
                    "there is no application fee; beware of anyone charging for this posting"])
    thread = [("JobBoard","recruiter","Public service vacancy announcement: administrative officer, applications open until month-end."),
              ("JobBoard","candidate","Where do I apply?"),
              ("JobBoard","recruiter",cap(q1)+".")]
    ev = [(q1,"Official portal-only application with an explicit anti-fee warning.")]
    return thread, ev, [], "none", "Apply only via the official portal linked from the ministry site."

def legit_small_business(rng):
    city = pick(rng, CITY); name = pick(rng, FIRST)
    q1 = pick(rng, [f"we run a small cafe in {city} and need a weekend barista",
                    f"our family shop in {city} is hiring a cashier, walk-ins welcome",
                    f"small bakery in {city} looking for a morning assistant"])
    q2 = pick(rng, ["come by the shop for a trial shift, paid in cash at the end of the day",
                    "interview at the shop, bring your ID for the employment form after hiring",
                    "pay is monthly by bank transfer, contract signed at the shop"])
    thread = [("WhatsApp","recruiter",f"Hi, I'm {name}. "+cap(q1)+"."),
              ("WhatsApp","candidate","What are the hours and pay?"),
              ("WhatsApp","recruiter","Weekends 8 to 4, standard local rate. "+cap(q2)+".")]
    ev = [(q1,"Specific local business with a physical location."),
          (q2,"In-person process; documents only after hiring, for the employment form.")]
    return thread, ev, [], "none", "Visit the shop in person to confirm it exists before sharing documents."

def legit_internship(rng):
    co = pick(rng, COMPANY)
    q1 = pick(rng, [f"our 3-month internship at {co} includes a monthly stipend and a mentor",
                    f"{co} internship program: stipend, training plan, and certificate on completion",
                    f"interns at {co} join a real team with a named supervisor"])
    q2 = pick(rng, ["selection is by application and interview on our careers page",
                    "we never charge interns; report anyone asking for a placement fee",
                    "the offer letter is issued before the start date, no deposit required"])
    thread = [("Email","recruiter",cap(q1)+"."),
              ("Email","candidate","How do I apply?"),
              ("Email","recruiter",cap(q2)+".")]
    ev = [(q1,"Structured program with stipend and mentorship."),
          (q2,"Explicit anti-fee stance and formal offer process.")]
    return thread, ev, [], "none", "Apply via the careers page and keep the offer letter before starting."

def legit_thai(rng):
    q1 = pick(rng, ["บริษัทเปิดรับสมัครพนักงานประจำ สมัครผ่านเว็บไซต์บริษัทเท่านั้น",
                    "รับสมัครพนักงานคลังสินค้า มีประกันสังคม สัมภาษณ์ที่สำนักงานใหญ่",
                    "โรงแรมเปิดรับพนักงานต้อนรับ สมัครด้วยตนเองที่ฝ่ายบุคคล"])
    q2 = pick(rng, ["ไม่มีค่าใช้จ่ายในการสมัครทุกขั้นตอน",
                    "บริษัทไม่เรียกเก็บเงินจากผู้สมัคร หากมีผู้แอบอ้างโปรดแจ้ง",
                    "สัญญาจ้างและเงินเดือนระบุชัดเจนก่อนเริ่มงาน"])
    thread = [("LINE","recruiter","สวัสดีค่ะ "+q1),
              ("LINE","candidate","ต้องเสียค่าใช้จ่ายอะไรไหมครับ"),
              ("LINE","recruiter",q2+"ค่ะ เข้ามาสัมภาษณ์ที่บริษัทได้เลย")]
    ev = [(q1,"สมัครผ่านช่องทางทางการของบริษัท"),
          (q2,"ยืนยันไม่มีการเรียกเก็บเงินจากผู้สมัคร")]
    return thread, ev, [], "none", "ตรวจสอบเว็บไซต์บริษัทและไปสัมภาษณ์ที่สำนักงานจริง"

LEGIT_FAMILIES = [legit_corporate, legit_agency, legit_platform, legit_university,
                  legit_referral, legit_government, legit_small_business,
                  legit_internship, legit_thai]

# ---------- uncertain families (mixed signals, no decisive ask yet)

def unc_vague(rng):
    ch = pick(rng, ["WhatsApp","Telegram"]); pay = amt(rng, 800, 2500)
    q1 = pick(rng, [f"remote work available, {pay} monthly, details after screening",
                    f"we are hiring online staff, salary {pay}, flexible schedule",
                    f"work from home opportunity, {pay} per month, limited slots"])
    thread = [(ch,"recruiter","Hello, "+q1+"."),
              (ch,"candidate","Which company is this? What is the work?"),
              (ch,"recruiter","We are an international team. Send your resume and we will explain on a call.")]
    ev = [(q1,"Pay is stated without company name, role, or duties."),
          ("Send your resume and we will explain on a call","Details are deferred until after personal data is shared.")]
    return thread, ev, ["fake_recruiter"], "lure", \
        "Ask for the legal company name, website, and written job description before sending any documents."

def unc_high_pay(rng):
    role = pick(rng, ROLE); pay = amt(rng, 3000, 6000)
    q1 = pick(rng, [f"{role} wanted, {pay} monthly, 4 hours a day",
                    f"hiring {role}, salary {pay}, work from anywhere",
                    f"{pay} a month for part-time {role} work, start immediately"])
    q2 = pick(rng, ["interview is by chat only, no video needed",
                    "no experience required, training provided online",
                    "we hire fast, decision within one day"])
    thread = [("JobBoard","recruiter",cap(q1)+"."),
              ("JobBoard","candidate","That pay seems high for the role. Is it full-time?"),
              ("JobBoard","recruiter",cap(q2)+".")]
    ev = [(q1,"Pay is far above market for the role and hours."),
          (q2,"Chat-only hiring with no experience bar is unusual but not yet a money ask.")]
    return thread, ev, ["unrealistic_pay"], "lure", \
        "Verify the employer independently and insist on a video interview and written contract before sharing ID or bank details."

def unc_personal_email(rng):
    name = pick(rng, FIRST); role = pick(rng, ROLE)
    q1 = pick(rng, [f"I run a small design studio and need a {role}, writing from my personal email",
                    f"small startup here, hiring a {role}, our website is still being built",
                    f"freelance team lead looking for a {role}, no company email yet"])
    q2 = pick(rng, ["we can do a video call and a small paid trial first",
                    "payment by bank transfer after invoice, contract by email",
                    "happy to share references from previous contractors"])
    thread = [("Email","recruiter",f"Hi, I'm {name}. "+cap(q1)+"."),
              ("Email","candidate","How would payment and contract work?"),
              ("Email","recruiter",cap(q2)+".")]
    ev = [(q1,"Personal email and no verifiable company presence are weak signals."),
          (q2,"Paid trial, invoice, and references are legitimacy signals that offset them.")]
    return thread, ev, [], "none", \
        "Do the video call, check references, and start with the small paid trial before committing."

def unc_whatsapp_move(rng):
    co = pick(rng, COMPANY)
    q1 = pick(rng, ["can we continue on WhatsApp? Our team coordinates there",
                    "let's move to WhatsApp for scheduling, easier for everyone",
                    "add me on WhatsApp and I will send the interview details"])
    q2 = pick(rng, ["the interview is with the hiring manager on video, 45 minutes",
                    "you will receive a calendar invite from our company domain",
                    "the job description PDF is attached here for your review"])
    thread = [("LinkedIn","recruiter",f"Thanks for applying to {co}. "+cap(q1)+"?"),
              ("LinkedIn","candidate","Sure. What are the next steps?"),
              ("LinkedIn","recruiter",cap(q2)+".")]
    ev = [(q1,"Moving to a personal chat channel is a common scam step."),
          (q2,"A real video interview and company-domain invite point the other way.")]
    return thread, ev, ["off_platform_lure"], "lure", \
        "Keep key steps on email from the company domain; verify the invite sender before sharing documents."

def unc_commission(rng):
    q1 = pick(rng, ["commission-only sales role, top earners make five figures monthly",
                    "be your own boss, income depends on your effort, no cap",
                    "direct sales opportunity, build your team and earn overrides"])
    q2 = pick(rng, ["there is a starter kit, but many reps earn it back in week one",
                    "training is free, materials are at cost",
                    "no salary, but the product sells itself"])
    thread = [("WhatsApp","recruiter",cap(q1)+". Interested?"),
              ("WhatsApp","candidate","Is there a base salary or any costs?"),
              ("WhatsApp","recruiter",cap(q2)+".")]
    ev = [(q1,"Commission-only with uncapped-earnings framing resembles MLM recruitment."),
          (q2,"A paid starter kit is a cost to work, though small and disclosed.")]
    return thread, ev, ["advance_fee"], "lure", \
        "Ask for average (not top) earnings, refund terms for the kit, and a written agreement before paying anything."

def unc_crypto_company(rng):
    name = pick(rng, FIRST)
    q1 = pick(rng, ["we are a licensed digital-asset exchange hiring support agents",
                    "crypto exchange support role, salary in stablecoin or bank transfer, your choice",
                    "our exchange is hiring remote support, contract and payroll via a global EOR"])
    q2 = pick(rng, ["please complete the assessment on our careers page",
                    "we will never ask you to fund a wallet or trade your own money",
                    "background check is done by a third-party provider after the offer"])
    thread = [("Email","recruiter",f"Hello, {name} from talent acquisition. "+cap(q1)+"."),
              ("Email","candidate","How is salary paid?"),
              ("Email","recruiter",cap(q2)+".")]
    ev = [(q1,"Crypto industry alone is not fraud, but licensing claims need verification."),
          (q2,"Explicit no-deposit stance and formal process are positive signals.")]
    return thread, ev, [], "none", \
        "Verify the exchange's license with the regulator and apply only via its official careers page."

def unc_overseas_vague(rng):
    city = pick(rng, CITY)
    q1 = pick(rng, [f"jobs in {city} for foreign workers, good salary, agent will arrange everything",
                    f"work in {city}, employer handles visa and housing, apply through us",
                    f"overseas placement to {city}, many positions, fast processing"])
    thread = [("WhatsApp","recruiter",cap(q1)+"."),
              ("WhatsApp","candidate","Which employer and what salary?"),
              ("WhatsApp","recruiter","Details after you send your passport copy for eligibility check.")]
    ev = [(q1,"No employer, salary, or license information is provided."),
          ("send your passport copy for eligibility check","Passport requested before any verifiable details.")]
    return thread, ev, ["document_harvesting","fake_recruiter"], "lure", \
        "Do not send passport copies. Ask for the agency license and employer name, and check the labor ministry list."

UNC_FAMILIES = [unc_vague, unc_high_pay, unc_personal_email, unc_whatsapp_move,
                unc_commission, unc_crypto_company, unc_overseas_vague]

# ---------- assembly

RISK = {"scam": (78, 98), "legit": (2, 22), "uncertain": (38, 68)}

def render(thread):
    return "\n".join(f"[{ch}] {sp}: {tx}" for ch, sp, tx in thread)

def make_row(rng, idx, prefix, verdict, families):
    fam = families[idx % len(families)] if rng.random() < 0.85 else pick(rng, families)
    thread, ev, tactics, stage, nxt = fam(rng)
    joined = "\n".join(tx for _, _, tx in thread)
    ev = [(q if q in joined else cap(q), w) for q, w in ev]
    lo, hi = RISK[verdict]
    output = {
        "verdict": verdict,
        "risk_score": rng.randint(lo, hi),
        "evidence": [{"quote": q, "why": w} for q, w in ev],
        "tactics": tactics,
        "attribution_stage": stage,
        "safe_next_step": nxt,
    }
    return {
        "id": f"{prefix}-{idx+1:03d}",
        "channels": sorted({ch for ch, _, _ in thread}),
        "thread": [{"channel": ch, "speaker": sp, "text": tx} for ch, sp, tx in thread],
        "input_text": render(thread),
        "output": output,
    }

def norm(t): return re.sub(r"[^a-zก-๙一-鿿 ]", "", t.lower())

def build(prefix, counts, seed, exclude=frozenset()):
    rng = random.Random(seed)
    rows = []
    seen = {hashlib.sha256(t.encode()).hexdigest() for t in exclude}
    seen_norm = {norm(t) for t in exclude}
    plan = ([("scam", SCAM_FAMILIES)] * counts["scam"] +
            [("legit", LEGIT_FAMILIES)] * counts["legit"] +
            [("uncertain", UNC_FAMILIES)] * counts["uncertain"])
    rng.shuffle(plan)
    counters = collections.Counter()
    for verdict, families in plan:
        for attempt in range(200):
            row = make_row(rng, counters[verdict] + attempt, prefix, verdict, families)
            h = hashlib.sha256(row["input_text"].encode()).hexdigest()
            if h not in seen and norm(row["input_text"]) not in seen_norm:
                seen.add(h); counters[verdict] += 1
                row["id"] = f"{prefix}-{len(rows)+1:03d}"
                rows.append(row); break
        else:
            raise RuntimeError(f"could not generate unique {verdict} row")
    return rows

def validate(rows, name):
    for r in rows:
        joined = "\n".join(m["text"] for m in r["thread"])
        for e in r["output"]["evidence"]:
            assert e["quote"] in joined, f"{name} {r['id']}: quote not verbatim: {e['quote']!r}"
            assert e["quote"] in r["input_text"]
        assert r["output"]["verdict"] in ("scam", "legit", "uncertain")
        lo, hi = RISK[r["output"]["verdict"]]
        assert lo <= r["output"]["risk_score"] <= hi
        if r["output"]["verdict"] == "scam":
            assert r["output"]["tactics"], f"{name} {r['id']}: scam without tactics"
    dist = collections.Counter(r["output"]["verdict"] for r in rows)
    tac = collections.Counter(t for r in rows for t in r["output"]["tactics"])
    lang = collections.Counter()
    for r in rows:
        t = r["input_text"]
        lang["thai" if re.search(r"[ก-๙]", t) else "chinese" if re.search(r"[一-鿿]", t) else "english"] += 1
    print(f"{name}: {len(rows)} rows, verdicts={dict(dist)}, languages={dict(lang)}")
    print(f"{name}: tactics={dict(tac.most_common())}")
    return dist, tac, lang

def main():
    seed_rows = build("seed", {"scam": 165, "legit": 90, "uncertain": 45}, seed=20261212)
    hold_rows = build("holdout", {"scam": 55, "legit": 30, "uncertain": 15}, seed=20261213,
                      exclude={r["input_text"] for r in seed_rows})
    seed_texts = {r["input_text"] for r in seed_rows}
    overlap = [r["id"] for r in hold_rows if r["input_text"] in seed_texts]
    assert not overlap, f"holdout overlaps seed: {overlap}"
    # near-duplicate guard: normalized text without digits/names
    seed_norm = {norm(r["input_text"]) for r in seed_rows}
    near = [r["id"] for r in hold_rows if norm(r["input_text"]) in seed_norm]
    print(f"exact overlap: 0; normalized near-duplicates vs seed: {len(near)} {near}")
    for rows, fn in [(seed_rows, "seed.jsonl"), (hold_rows, "holdout.jsonl")]:
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        # re-parse check
        with open(os.path.join(OUT, fn), encoding="utf-8") as f:
            parsed = [json.loads(line) for line in f if line.strip()]
        assert len(parsed) == len(rows)
        validate(parsed, fn)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
