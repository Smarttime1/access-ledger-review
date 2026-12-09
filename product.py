PRODUCT = {'slug': 'access-ledger-review',
 'name': 'Access Ledger Review',
 'pitch_ar': 'لمسؤول الهويات ومدير النظام: يحوّل جرد الحسابات إلى أولويات مراجعة، بدءاً من '
             'الحسابات المميّزة بلا MFA والخاملة حسب تاريخ مرجعي ثابت.',
 'mission_ar': 'تسوي مراجعة فصلية للصلاحيات. راجع حسابين مفعّلين في العينة واختَر الحساب اللي '
               'تتواصل مع مالكه أولاً.',
 'interpret_ar': 'الحساب 1 مفعّل ومميّز وبلا MFA وتجاوز 90 يوماً من الخمول. الحساب 2 لا يظهر '
                 'كأولوية ضمن المدخلات، لا يعني ذلك أنه آمن بكل الجوانب.',
 'next_ar': 'تحقق من سبب استمرار الحساب 1 واطلب تفعيل MFA أو إلغاء امتيازه إذا لم يعد له عمل.',
 'limit_ar': 'يعتمد على جرد JSON ووقت as_of ومؤشر MFA كما صُدِّرت؛ لا يتصل بدليل هويات ولا يتثبت '
             'من كون الحساب خاملاً في نظام آخر.',
 'target': 'high',
 'group': 'operations',
 'group_ar': 'تشغيل واستجابة أمنية',
 'format_ar': 'JSON: as_of، dormant_days اختياري، accounts (enabled، privileged، mfa، '
              'last_active).',
 'example': 'examples/identities.json',
 'command': 'identity-review',
 'view_title': 'مراجعة دورة وصول الحسابات',
 'view_metrics': [['accounts', 'حسابات بالجرد'],
                  ['enabled', 'حسابات مفعّلة'],
                  ['dormant_days', 'عتبة الخمول بالأيام'],
                  ['as_of', 'وقت المرجع UTC']]}
