"use strict";

/* ==========================================================================
   Portal Interaktif Akademi Dalaman — Client Application
   ========================================================================== */
const I18N = {
  ms: {
    "nav.section": "Ruang Belajar",
    "nav.overview": "Ringkasan Portal",
    "nav.inProgress": "Sedang Diikuti",
    "nav.catalog": "Katalog Kursus 2027",
    "nav.process": "Aliran & Polisi",
    "nav.faq": "Soalan Lazim",
    "nav.myRegs": "Pendaftaran Saya",
    "nav.adminPanel": "Panel Admin",
    "nav.staffView": "Paparan Kakitangan",
    "nav.loginPortal": "Log Masuk Portal",
    "nav.login": "Log Masuk",
    "nav.logout": "Log Keluar",
    "topbar.subtitle": "Portal Latihan & Bahan Kursus Dalaman",
    "topbar.verifyCert": "Semak Sijil",
    "hero.eyebrow": "Perancangan Latihan 2027 · BPT Sabah",
    "hero.heading": "Pusat Latihan & Bahan Kursus Dalaman Seksyen Penawanan Data.",
    "hero.lead": "Ikuti modul pembacaan berjejak untuk MySPD V2, WadahUkur, ArcGIS Pro, LiDAR, dan SOP UAV — lengkapkan bacaan wajib, lulus kuiz rawak, dan jana sijil digital rasmi anda.",
    "hero.ctaPrimary": "Mula Teroka 8 Kursus",
    "hero.ctaSecondary": "Kemajuan Saya",
    "hero.pillar1Title": "Bacaan Wajib",
    "hero.pillar1Desc": "Pemasa 60 saat setiap modul nota",
    "hero.pillar2Title": "Kuiz & Sijil QR",
    "hero.pillar2Desc": "Soalan rawak & sijil terus dicetak",
    "hero.pillar3Title": "Storan Awan",
    "hero.upcomingTitle": "Jadual Terdekat",
    "hero.adminPrompt": "Pentadbir latihan?",
    "hero.openAdmin": "Buka Panel Admin",
    "learning.eyebrow": "Kemajuan Peribadi",
    "learning.heading": "Kursus Sedang Diikuti & Sijil Saya",
    "learning.statInProgress": "Sedang Diikuti",
    "learning.statCompleted": "Tamat & Lulus",
    "learning.statCertificates": "Sijil",
    "learning.statHours": "Sasaran Tahunan",
    "catalog.eyebrow": "Katalog Rasmi 2027",
    "catalog.heading": "Senarai Kursus & Latihan Seksyen Penawanan Data",
    "catalog.note": "Klik Mula Belajar untuk membaca modul & menjawab kuiz, atau Nota & Butiran untuk memuat turun bahan.",
    "catalog.searchPlaceholder": "Cari tajuk kursus, kod (cth: SPD-04, ArcGIS, UAV)...",
    "catalog.formatLabel": "Format:",
    "catalog.formatAll": "Semua Format",
    "catalog.formatInPerson": "Bersemuka",
    "catalog.formatOnline": "Dalam Talian",
    "catalog.formatHybrid": "Hibrid",
    "catalog.catAll": "Semua Bidang",
    "catalog.catGeneric": "Generik",
    "catalog.catTraining": "Latihan (ArcGIS Pro & LiDAR)",
    "catalog.catFunctional": "Fungsian (UAV)",
    "catalog.resetFilters": "Set semula penapis",
    "catalog.emptyTitle": "Tiada kursus yang sepadan dengan carian anda",
    "catalog.emptyDesc": "Cuba kata kunci lain atau set semula pilihan kategori dan format untuk melihat semua 8 sesi.",
    "catalog.emptyBtn": "Papar Semua Kursus",
    "process.eyebrow": "Aliran Latihan",
    "process.heading": "3 Langkah Selesai & Bersijil",
    "process.step1Title": "Log Masuk & Baca Modul",
    "process.step1Desc": "Log masuk dengan ID Kakitangan rasmi anda, baca setiap modul sekurang-kurangnya 60 saat hingga mencapai 100%.",
    "process.step2Title": "Lulus Kuiz Penilaian Rawak",
    "process.step2Desc": "Jawab soalan daripada bank soalan yang dirawak khas. Jika belum lulus, anda boleh mengulang dengan susunan baharu.",
    "process.step3Title": "Jana Sijil & Rekod Jam",
    "process.step3Desc": "Sijil penyertaan digital berkod QR dijana secara automatik dan jam latihan dikira ke sasaran tahunan anda.",
    "faq.eyebrow": "Rujukan Pantas",
    "faq.heading": "Soalan Lazim",
    "faq.q1": "Mengapa butang seterusnya tidak terus muncul semasa membaca nota?",
    "faq.a1": "Setiap modul nota mempunyai pemasa bacaan wajib 60 saat bagi memastikan kandungan benar-benar dibaca sebelum menandakan modul selesai.",
    "faq.q2": "Di manakah nota PDF/slaid kursus boleh dimuat turun?",
    "faq.a2": "Klik Nota & Butiran pada mana-mana kad kursus untuk memuat turun fail atau membuka pautan yang dimuat naik oleh Admin.",
    "faq.q3": "Bagaimana jika gagal kuiz penilaian?",
    "faq.a3": "Anda boleh terus klik Ulang Jawab Kuiz. Sistem akan menjana set dan susunan pilihan jawapan baharu secara rawak sehingga anda lulus.",
    "faq.q4": "Di manakah rekod kursus dan sijil disimpan?",
    "faq.a4": "Semua rekod kursus, kemajuan bacaan, kuiz, dan sijil disegerakkan terus ke storan Google Drive rasmi portal.",
    "footer.sub": "Bahagian Pemetaan Topografi Sabah (BPTSBH) · Portal Latihan & Bahan Kursus Dalaman",
    "footer.verifyCert": "Semak & Sah Sijil",
    "footer.disclaimer": "Penafian & Privasi",
    "footer.cookies": "Tetapan Kuki",
    "footer.bottom": "Portal Latihan & Bahan Kursus Dalaman · Seksyen Penawanan Data",
    "login.eyebrow": "Akses Portal",
    "login.title": "Log Masuk",
    "login.tabStaff": "Kakitangan",
    "login.tabAdmin": "Admin Latihan",
    "login.staffNotice": "Hanya kakitangan yang telah didaftarkan oleh Admin Latihan dalam senarai rasmi SPD boleh log masuk.",
    "login.staffIdLabel": "ID Kakitangan *",
    "login.staffIdPlaceholder": "Contoh: SPD-001 atau EMP-2048",
    "login.staffPinLabel": "PIN / Kata Laluan (Jika ditetapkan Admin)",
    "login.staffPinPlaceholder": "Biarkan kosong jika tiada PIN",
    "login.staffSubmit": "Masuk sebagai Kakitangan",
    "login.adminUserLabel": "Nama Pengguna Admin *",
    "login.adminPassLabel": "Kata Laluan *",
    "login.adminPassPlaceholder": "Masukkan kata laluan",
    "login.adminSubmit": "Masuk ke Panel Admin",
    "common.cancel": "Batal",
    "admin.eyebrow": "Ruang Kerja Pentadbir",
    "admin.heading": "Panel Admin — Kursus, Nota & Peserta",
    "admin.subtitle": "Jana modul bacaan & bank kuiz daripada fail PDF/DOCX, urus bahan kursus, dan eksport laporan KPI latihan.",
    "admin.generateBtn": "+ Jana Kursus daripada Nota",
    "admin.newCourseBtn": "+ Tambah Kursus",
    "admin.tabCourses": "Urus Kursus & Bahan",
    "admin.tabParticipants": "Senarai Peserta",
    "admin.tabProgress": "Kemajuan & Sijil",
    "admin.tabStaff": "Senarai Kakitangan",
    "admin.tabStorage": "Storan Google Drive",
    "cookie.title": "Notis Kuki & Penafian Portal",
    "cookie.text": "Portal ini menggunakan kuki sesi wajib (akademi_session) untuk log masuk, pemasa bacaan 60 saat, dan sijil anda.",
    "cookie.readMore": "Baca Penafian & Privasi",
    "cookie.essential": "Kuki Wajib Sahaja",
    "cookie.accept": "Terima & Teruskan",
    "changepw.eyebrow": "Keselamatan Akaun",
    "changepw.title": "Tukar Kata Laluan Baharu",
    "changepw.notice": "Anda sedang menggunakan kata laluan sementara. Sila tetapkan kata laluan peribadi baharu (sekurang-kurangnya 6 aksara) sebelum meneruskan ke portal.",
    "changepw.currentLabel": "Kata Laluan Sementara / Semasa *",
    "changepw.newLabel": "Kata Laluan Baharu (min 6 aksara) *",
    "changepw.confirmLabel": "Sahkan Kata Laluan Baharu *",
    "changepw.submit": "Simpan Kata Laluan Baharu"
  },
  en: {
    "nav.section": "Learning Space",
    "nav.overview": "Portal Overview",
    "nav.inProgress": "In Progress",
    "nav.catalog": "2027 Course Catalog",
    "nav.process": "Process & Policy",
    "nav.faq": "FAQ",
    "nav.myRegs": "My Registrations",
    "nav.adminPanel": "Admin Panel",
    "nav.staffView": "Staff View",
    "nav.loginPortal": "Portal Sign In",
    "nav.login": "Sign In",
    "nav.logout": "Sign Out",
    "topbar.subtitle": "Internal Training & Course Materials Portal",
    "topbar.verifyCert": "Verify Cert",
    "hero.eyebrow": "2027 Training Plan · BPT Sabah",
    "hero.heading": "Data Capture Section Internal Training & Course Materials Hub.",
    "hero.lead": "Follow tracked reading modules for MySPD V2, WadahUkur, ArcGIS Pro, LiDAR, and UAV SOPs — complete mandatory reading, pass randomized quizzes, and generate your official digital certificate.",
    "hero.ctaPrimary": "Explore 8 Courses",
    "hero.ctaSecondary": "My Progress",
    "hero.pillar1Title": "Mandatory Reading",
    "hero.pillar1Desc": "60-second timer per note module",
    "hero.pillar2Title": "Quiz & QR Cert",
    "hero.pillar2Desc": "Randomized questions & instant print",
    "hero.pillar3Title": "Cloud Storage",
    "hero.upcomingTitle": "Upcoming Schedule",
    "hero.adminPrompt": "Training admin?",
    "hero.openAdmin": "Open Admin Panel",
    "learning.eyebrow": "Personal Progress",
    "learning.heading": "My Active Courses & Certificates",
    "learning.statInProgress": "In Progress",
    "learning.statCompleted": "Completed & Passed",
    "learning.statCertificates": "Certificates",
    "learning.statHours": "Annual Target",
    "catalog.eyebrow": "Official 2027 Catalog",
    "catalog.heading": "Data Capture Section Courses & Training List",
    "catalog.note": "Click Start Learning to read modules & take the quiz, or Notes & Details to download materials.",
    "catalog.searchPlaceholder": "Search course title, code (e.g. SPD-04, ArcGIS, UAV)...",
    "catalog.formatLabel": "Format:",
    "catalog.formatAll": "All Formats",
    "catalog.formatInPerson": "In-Person",
    "catalog.formatOnline": "Online",
    "catalog.formatHybrid": "Hybrid",
    "catalog.catAll": "All Fields",
    "catalog.catGeneric": "Generic",
    "catalog.catTraining": "Training (ArcGIS Pro & LiDAR)",
    "catalog.catFunctional": "Functional (UAV)",
    "catalog.resetFilters": "Reset filters",
    "catalog.emptyTitle": "No courses match your search",
    "catalog.emptyDesc": "Try another keyword or reset the category and format filters to view all 8 sessions.",
    "catalog.emptyBtn": "Show All Courses",
    "process.eyebrow": "Training Flow",
    "process.heading": "3 Steps to Complete & Get Certified",
    "process.step1Title": "Sign In & Read Modules",
    "process.step1Desc": "Sign in with your official Staff ID and read each module for at least 60 seconds until you reach 100%.",
    "process.step2Title": "Pass Randomized Quiz",
    "process.step2Desc": "Answer questions drawn randomly from the question bank. If you don't pass, retry with a fresh shuffled set.",
    "process.step3Title": "Generate Certificate & Log Hours",
    "process.step3Desc": "Your QR-verified digital certificate is issued automatically and training hours count toward your annual target.",
    "faq.eyebrow": "Quick Reference",
    "faq.heading": "Frequently Asked Questions",
    "faq.q1": "Why doesn't the Next button appear immediately while reading notes?",
    "faq.a1": "Each note module has a mandatory 60-second reading timer to ensure the material is properly reviewed before marking it complete.",
    "faq.q2": "Where can I download course PDF notes or slides?",
    "faq.a2": "Click Notes & Details on any course card to download files or open reference links uploaded by Admin.",
    "faq.q3": "What happens if I fail the assessment quiz?",
    "faq.a3": "Click Retry Quiz right away. The system will generate a new randomized question and answer order until you pass.",
    "faq.q4": "Where are course records and certificates stored?",
    "faq.a4": "All course records, reading progress, quizzes, and certificates sync directly to the portal's official Google Drive storage.",
    "footer.sub": "Sabah Topographic Mapping Division (BPTSBH) · Internal Training & Course Materials Portal",
    "footer.verifyCert": "Verify Certificate",
    "footer.disclaimer": "Disclaimer & Privacy",
    "footer.cookies": "Cookie Settings",
    "footer.bottom": "Internal Training & Course Materials Portal · Data Capture Section",
    "login.eyebrow": "Portal Access",
    "login.title": "Sign In",
    "login.tabStaff": "Staff",
    "login.tabAdmin": "Training Admin",
    "login.staffNotice": "Only staff registered by the Training Admin in the official SPD directory may sign in.",
    "login.staffIdLabel": "Staff ID *",
    "login.staffIdPlaceholder": "Example: SPD-001 or EMP-2048",
    "login.staffPinLabel": "PIN / Password (If set by Admin)",
    "login.staffPinPlaceholder": "Leave blank if no PIN is set",
    "login.staffSubmit": "Sign In as Staff",
    "login.adminUserLabel": "Admin Username *",
    "login.adminPassLabel": "Password *",
    "login.adminPassPlaceholder": "Enter password",
    "login.adminSubmit": "Enter Admin Panel",
    "common.cancel": "Cancel",
    "admin.eyebrow": "Administrator Workspace",
    "admin.heading": "Admin Panel — Courses, Notes & Staff",
    "admin.subtitle": "Generate reading modules & quiz banks from PDF/DOCX files, manage course materials, and export training KPI reports.",
    "admin.generateBtn": "+ Generate Course from Notes",
    "admin.newCourseBtn": "+ Add Course",
    "admin.tabCourses": "Manage Courses & Notes",
    "admin.tabParticipants": "Participants",
    "admin.tabProgress": "Progress & Certs",
    "admin.tabStaff": "Staff Directory",
    "admin.tabStorage": "Google Drive Storage",
    "cookie.title": "Cookie & Portal Disclaimer Notice",
    "cookie.text": "This portal uses an essential session cookie (akademi_session) for login, the 60-second reading timer, and your certificates.",
    "cookie.readMore": "Read Disclaimer & Privacy",
    "cookie.essential": "Essential Only",
    "cookie.accept": "Accept & Continue",
    "changepw.eyebrow": "Account Security",
    "changepw.title": "Set New Password",
    "changepw.notice": "You are using a temporary password. Please set your own new password (at least 6 characters) before continuing to the portal.",
    "changepw.currentLabel": "Temporary / Current Password *",
    "changepw.newLabel": "New Password (min 6 characters) *",
    "changepw.confirmLabel": "Confirm New Password *",
    "changepw.submit": "Save New Password"
  }
};

function getSavedLang() {
  try {
    const saved = window.localStorage.getItem("wadahukur_lang");
    return saved === "en" ? "en" : "ms";
  } catch {
    return "ms";
  }
}

const state = {
  lang: getSavedLang(),
  user: null,
  storage: null,
  aiGateway: { enabled: false, defaultModel: "qwen3.6-27b", models: ["qwen3.6-27b", "qwen3.8-27b"] },
  usingDefaultAdminPass: false,
  courses: [],
  myRegistrations: [],
  adminRegistrations: [],
  search: "",
  category: "semua",
  format: "semua",
  adminViewActive: false,
  adminActiveTab: "courses",
  adminRegFilterCourse: "semua",
  adminProgressRows: [],
  adminStaffList: [],
  lastGeneratedCredentials: [],
  adminProgStatusFilter: "semua",
  adminProgCourseFilter: "semua",
  activeMaterialsCourseId: null,
  activeCertVerifyUrl: "",
  contentEditor: {
    courseId: null,
    modules: [],
    quiz: []
  },
  pendingLearnCourseId: null,
  learning: {
    course: null,
    modules: [],
    progress: null,
    minReadSeconds: 60,
    activeView: "module", // "module" | "quiz" | "result"
    activeModuleIndex: 0,
    timerModuleId: null,
    timerRemaining: 0,
    timerIntervalId: null,
    quizAttemptId: null,
    quizQuestions: [],
    quizResult: null
  }
};

const els = {
  // Header & Navigation
  primaryNav: document.getElementById("primaryNav"),
  openRegistrationsBtn: document.getElementById("openRegistrationsBtn"),
  registeredCountBadge: document.getElementById("registeredCountBadge"),
  toggleAdminViewBtn: document.getElementById("toggleAdminViewBtn"),
  openLoginBtn: document.getElementById("openLoginBtn"),
  userMenu: document.getElementById("userMenu"),
  userChipLabel: document.getElementById("userChipLabel"),
  logoutBtn: document.getElementById("logoutBtn"),
  mobileMenuBtn: document.getElementById("mobileMenuBtn"),
  mobileNav: document.getElementById("mobileNav"),
  mobileRegistrationsBtn: document.getElementById("mobileRegistrationsBtn"),
  mobileRegisteredCount: document.getElementById("mobileRegisteredCount"),
  mobileToggleAdminBtn: document.getElementById("mobileToggleAdminBtn"),
  mobileLoginBtn: document.getElementById("mobileLoginBtn"),
  mobileLogoutBtn: document.getElementById("mobileLogoutBtn"),
  statusToast: document.getElementById("statusToast"),

  // Workspaces
  staffWorkspace: document.getElementById("staffWorkspace"),
  adminWorkspace: document.getElementById("adminWorkspace"),

  // Staff View Elements
  myLearningStats: document.getElementById("myLearningStats"),
  statInProgress: document.getElementById("statInProgress"),
  statCompleted: document.getElementById("statCompleted"),
  statCertificates: document.getElementById("statCertificates"),
  statHours: document.getElementById("statHours"),
  myLearningBody: document.getElementById("myLearningBody"),
  heroVerifyCertBtn: document.getElementById("heroVerifyCertBtn"),
  heroStorageLabel: document.getElementById("heroStorageLabel"),
  heroStorageTag: document.getElementById("heroStorageTag"),
  heroAdminLoginLink: document.getElementById("heroAdminLoginLink"),
  footerStorageSummary: document.getElementById("footerStorageSummary"),
  upcomingList: document.getElementById("upcomingList"),
  courseSearch: document.getElementById("courseSearch"),
  formatFilter: document.getElementById("formatFilter"),
  categoryTabs: document.getElementById("categoryTabs"),
  catalogResultCount: document.getElementById("catalogResultCount"),
  resetFiltersBtn: document.getElementById("resetFiltersBtn"),
  courseGrid: document.getElementById("courseGrid"),
  emptyCatalogState: document.getElementById("emptyCatalogState"),
  emptyResetBtn: document.getElementById("emptyResetBtn"),
  footerOpenRegistrationsBtn: document.getElementById("footerOpenRegistrationsBtn"),

  // Admin Workspace Elements
  adminStorageBadge: document.getElementById("adminStorageBadge"),
  adminGenerateCourseBtn: document.getElementById("adminGenerateCourseBtn"),
  adminNewCourseBtn: document.getElementById("adminNewCourseBtn"),
  adminTotalRegsCount: document.getElementById("adminTotalRegsCount"),
  adminTotalProgressCount: document.getElementById("adminTotalProgressCount"),
  adminTotalStaffCount: document.getElementById("adminTotalStaffCount"),
  adminTabCourses: document.getElementById("adminTabCourses"),
  adminTabParticipants: document.getElementById("adminTabParticipants"),
  adminTabProgress: document.getElementById("adminTabProgress"),
  adminTabStaff: document.getElementById("adminTabStaff"),
  adminTabStorage: document.getElementById("adminTabStorage"),
  adminCoursesTbody: document.getElementById("adminCoursesTbody"),
  adminRegCourseFilter: document.getElementById("adminRegCourseFilter"),
  adminRegsTbody: document.getElementById("adminRegsTbody"),
  adminProgStatusFilter: document.getElementById("adminProgStatusFilter"),
  adminProgCourseFilter: document.getElementById("adminProgCourseFilter"),
  adminProgressTbody: document.getElementById("adminProgressTbody"),
  adminStaffTbody: document.getElementById("adminStaffTbody"),
  adminNewStaffBtn: document.getElementById("adminNewStaffBtn"),
  adminBulkStaffBtn: document.getElementById("adminBulkStaffBtn"),
  storageStatusHeading: document.getElementById("storageStatusHeading"),
  storageStatusNote: document.getElementById("storageStatusNote"),
  storageStatusPill: document.getElementById("storageStatusPill"),

  // Login Dialog
  loginDialog: document.getElementById("loginDialog"),
  closeLoginDialog: document.getElementById("closeLoginDialog"),
  staffLoginForm: document.getElementById("staffLoginForm"),
  adminLoginForm: document.getElementById("adminLoginForm"),
  defaultAdminNotice: document.getElementById("defaultAdminNotice"),
  staffLoginError: document.getElementById("staffLoginError"),
  adminLoginError: document.getElementById("adminLoginError"),
  cancelStaffLogin: document.getElementById("cancelStaffLogin"),
  cancelAdminLogin: document.getElementById("cancelAdminLogin"),

  // Course Details Dialog
  detailsDialog: document.getElementById("detailsDialog"),
  closeDetailsDialog: document.getElementById("closeDetailsDialog"),
  closeDetailsFooterBtn: document.getElementById("closeDetailsFooterBtn"),
  detailsCourseCode: document.getElementById("detailsCourseCode"),
  detailsModalTitle: document.getElementById("detailsModalTitle"),
  detailsModalBody: document.getElementById("detailsModalBody"),
  detailsRegisterBtn: document.getElementById("detailsRegisterBtn"),

  // Registration Dialog
  registrationDialog: document.getElementById("registrationDialog"),
  closeRegDialog: document.getElementById("closeRegDialog"),
  cancelRegBtn: document.getElementById("cancelRegBtn"),
  regCourseCode: document.getElementById("regCourseCode"),
  regModalTitle: document.getElementById("regModalTitle"),
  regCourseSummary: document.getElementById("regCourseSummary"),
  regCourseId: document.getElementById("regCourseId"),
  registrationForm: document.getElementById("registrationForm"),
  regFormAlert: document.getElementById("regFormAlert"),
  regSuccessView: document.getElementById("regSuccessView"),
  regSuccessMessage: document.getElementById("regSuccessMessage"),
  viewMyRegsAfterSuccess: document.getElementById("viewMyRegsAfterSuccess"),
  doneRegSuccess: document.getElementById("doneRegSuccess"),

  // My Registrations Dialog
  registrationsDialog: document.getElementById("registrationsDialog"),
  closeMyRegsDialog: document.getElementById("closeMyRegsDialog"),
  doneMyRegsBtn: document.getElementById("doneMyRegsBtn"),
  myRegsList: document.getElementById("myRegsList"),

  // Admin Course Editor Dialog
  courseEditorDialog: document.getElementById("courseEditorDialog"),
  closeCourseEditor: document.getElementById("closeCourseEditor"),
  cancelCourseEditor: document.getElementById("cancelCourseEditor"),
  courseEditorTitle: document.getElementById("courseEditorTitle"),
  courseEditorForm: document.getElementById("courseEditorForm"),
  courseEditorError: document.getElementById("courseEditorError"),
  saveCourseBtn: document.getElementById("saveCourseBtn"),

  // Admin Staff Directory Dialogs
  staffEditorDialog: document.getElementById("staffEditorDialog"),
  closeStaffEditor: document.getElementById("closeStaffEditor"),
  cancelStaffEditor: document.getElementById("cancelStaffEditor"),
  staffEditorTitle: document.getElementById("staffEditorTitle"),
  staffEditorForm: document.getElementById("staffEditorForm"),
  staffEditorError: document.getElementById("staffEditorError"),
  saveStaffBtn: document.getElementById("saveStaffBtn"),
  staffBulkDialog: document.getElementById("staffBulkDialog"),
  closeStaffBulk: document.getElementById("closeStaffBulk"),
  cancelStaffBulk: document.getElementById("cancelStaffBulk"),
  staffBulkForm: document.getElementById("staffBulkForm"),
  staffBulkError: document.getElementById("staffBulkError"),
  submitStaffBulkBtn: document.getElementById("submitStaffBulkBtn"),
  staffCredentialsDialog: document.getElementById("staffCredentialsDialog"),
  closeStaffCredentials: document.getElementById("closeStaffCredentials"),
  doneStaffCredentialsBtn: document.getElementById("doneStaffCredentialsBtn"),
  copyStaffCredentialsBtn: document.getElementById("copyStaffCredentialsBtn"),
  staffCredentialsTbody: document.getElementById("staffCredentialsTbody"),
  changePasswordDialog: document.getElementById("changePasswordDialog"),
  changePasswordForm: document.getElementById("changePasswordForm"),
  changePasswordError: document.getElementById("changePasswordError"),
  cpLogoutBtn: document.getElementById("cpLogoutBtn"),
  cpSubmitBtn: document.getElementById("cpSubmitBtn"),

  // Admin Materials Manager Dialog
  materialsManagerDialog: document.getElementById("materialsManagerDialog"),
  closeMaterialsDialog: document.getElementById("closeMaterialsDialog"),
  materialsCourseCode: document.getElementById("materialsCourseCode"),
  materialsModalTitle: document.getElementById("materialsModalTitle"),
  adminMaterialsList: document.getElementById("adminMaterialsList"),
  uploadFileForm: document.getElementById("uploadFileForm"),
  uploadFileError: document.getElementById("uploadFileError"),
  uploadFileSubmitBtn: document.getElementById("uploadFileSubmitBtn"),
  addLinkForm: document.getElementById("addLinkForm"),
  addLinkError: document.getElementById("addLinkError"),
  addLinkSubmitBtn: document.getElementById("addLinkSubmitBtn"),

  // Admin Generate Course from Notes Dialog
  generateCourseDialog: document.getElementById("generateCourseDialog"),
  closeGenCourseDialog: document.getElementById("closeGenCourseDialog"),
  cancelGenCourse: document.getElementById("cancelGenCourse"),
  generateCourseForm: document.getElementById("generateCourseForm"),
  genCourseError: document.getElementById("genCourseError"),
  submitGenCourseBtn: document.getElementById("submitGenCourseBtn"),

  // Interactive Course Reader & Quiz Dialog
  learningDialog: document.getElementById("learningDialog"),
  closeLearningDialog: document.getElementById("closeLearningDialog"),
  learnCourseCode: document.getElementById("learnCourseCode"),
  learnCourseTitle: document.getElementById("learnCourseTitle"),
  learnProgressText: document.getElementById("learnProgressText"),
  learnStatusLabel: document.getElementById("learnStatusLabel"),
  learnProgressTrack: document.getElementById("learnProgressTrack"),
  learnProgressFill: document.getElementById("learnProgressFill"),
  learnModuleNav: document.getElementById("learnModuleNav"),
  learnMainPane: document.getElementById("learnMainPane"),

  // Certificate Dialog & Verification
  certificateDialog: document.getElementById("certificateDialog"),
  closeCertDialog: document.getElementById("closeCertDialog"),
  closeCertFooterBtn: document.getElementById("closeCertFooterBtn"),
  copyCertLinkBtn: document.getElementById("copyCertLinkBtn"),
  printCertBtn: document.getElementById("printCertBtn"),
  certificateSheet: document.getElementById("certificateSheet"),
  openVerifyCertBtn: document.getElementById("openVerifyCertBtn"),
  verifyCertDialog: document.getElementById("verifyCertDialog"),
  closeVerifyCertDialog: document.getElementById("closeVerifyCertDialog"),
  verifyCertForm: document.getElementById("verifyCertForm"),
  verifyCertInput: document.getElementById("verifyCertInput"),
  verifyCertError: document.getElementById("verifyCertError"),
  cancelVerifyCert: document.getElementById("cancelVerifyCert"),
  submitVerifyCertBtn: document.getElementById("submitVerifyCertBtn"),

  // Admin Course Content Editor
  courseContentDialog: document.getElementById("courseContentDialog"),
  closeContentEditor: document.getElementById("closeContentEditor"),
  cancelContentEditor: document.getElementById("cancelContentEditor"),
  courseContentForm: document.getElementById("courseContentForm"),
  contentEditorCode: document.getElementById("contentEditorCode"),
  contentEditorTitle: document.getElementById("contentEditorTitle"),
  contentCourseId: document.getElementById("contentCourseId"),
  contentPassScore: document.getElementById("contentPassScore"),
  contentQuizPick: document.getElementById("contentQuizPick"),
  editorModulesList: document.getElementById("editorModulesList"),
  editorQuizList: document.getElementById("editorQuizList"),
  addEditorModuleBtn: document.getElementById("addEditorModuleBtn"),
  addEditorQuestionBtn: document.getElementById("addEditorQuestionBtn"),
  courseContentError: document.getElementById("courseContentError"),
  saveCourseContentBtn: document.getElementById("saveCourseContentBtn"),

  // Disclaimer & Cookie Consent
  disclaimerDialog: document.getElementById("disclaimerDialog"),
  openDisclaimerBtn: document.getElementById("openDisclaimerBtn"),
  closeDisclaimerDialog: document.getElementById("closeDisclaimerDialog"),
  closeDisclaimerFooterBtn: document.getElementById("closeDisclaimerFooterBtn"),
  openCookieFromDisclaimerBtn: document.getElementById("openCookieFromDisclaimerBtn"),
  cookieConsentBanner: document.getElementById("cookieConsentBanner"),
  bannerOpenDisclaimerBtn: document.getElementById("bannerOpenDisclaimerBtn"),
  reopenCookieBannerBtn: document.getElementById("reopenCookieBannerBtn"),
  acceptEssentialCookiesBtn: document.getElementById("acceptEssentialCookiesBtn"),
  acceptAllCookiesBtn: document.getElementById("acceptAllCookiesBtn")
};

/* ==========================================================================
   Helpers & API Client
   ========================================================================== */
let toastTimer = null;

function showToast(message) {
  els.statusToast.textContent = message;
  els.statusToast.hidden = false;
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    els.statusToast.hidden = true;
  }, 3600);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatBytes(bytes) {
  const num = Number(bytes) || 0;
  if (num < 1024) return `${num} B`;
  if (num < 1024 * 1024) return `${(num / 1024).toFixed(1)} KB`;
  return `${(num / (1024 * 1024)).toFixed(2)} MB`;
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

async function apiFetch(url, options = {}) {
  const resp = await fetch(url, {
    credentials: "same-origin",
    ...options
  });
  let payload = {};
  const contentType = resp.headers.get("Content-Type") || "";
  if (contentType.includes("application/json")) {
    payload = await resp.json();
  }
  if (!resp.ok) {
    throw new Error(payload.error || `Permintaan gagal (${resp.status}).`);
  }
  return payload;
}

async function refreshBootstrap() {
  const data = await apiFetch("/api/bootstrap");
  state.user = data.user || null;
  state.storage = data.storage || null;
  if (data.aiGateway) {
    state.aiGateway = data.aiGateway;
  }
  state.usingDefaultAdminPass = Boolean(data.usingDefaultAdminPass);
  state.courses = data.courses || [];
  state.myRegistrations = data.myRegistrations || [];

  if (state.user && state.user.role === "admin") {
    state.adminRegistrations = state.myRegistrations;
    try {
      const report = await apiFetch("/api/admin/learning-report");
      state.adminProgressRows = report.rows || [];
    } catch {
      state.adminProgressRows = [];
    }
    try {
      const staffData = await apiFetch("/api/admin/staff");
      state.adminStaffList = staffData.staff || [];
    } catch {
      state.adminStaffList = [];
    }
  } else {
    state.adminRegistrations = [];
    state.adminProgressRows = [];
    state.adminStaffList = [];
    state.adminViewActive = false;
  }

  renderAll();

  if (state.user && state.user.role === "staff" && state.user.mustChangePassword) {
    openChangePasswordModal();
  }
}

function isRegisteredByCurrentStaff(courseId) {
  if (!state.user || state.user.role !== "staff") return false;
  return state.myRegistrations.some((r) => r.courseId === courseId);
}

function t(key) {
  const dict = I18N[state.lang] || I18N.ms;
  return dict[key] ?? I18N.ms[key] ?? key;
}

function isEn() {
  return state.lang === "en";
}

function applyLanguage(lang, shouldRender = true) {
  state.lang = lang === "en" ? "en" : "ms";
  document.documentElement.lang = state.lang;
  try {
    window.localStorage.setItem("wadahukur_lang", state.lang);
  } catch {
    // Abaikan jika storan tempatan disekat
  }

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    const translated = t(key);
    if (translated) {
      el.textContent = translated;
    }
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.dataset.i18nPlaceholder;
    const translated = t(key);
    if (translated) {
      el.setAttribute("placeholder", translated);
    }
  });

  document.querySelectorAll("#langSwitch .lang-btn").forEach((btn) => {
    const active = btn.dataset.lang === state.lang;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  });

  if (shouldRender) {
    renderAll();
  }
}

function getCourseStatus(course) {
  if (isRegisteredByCurrentStaff(course.id)) {
    return { label: isEn() ? "Registered" : "Telah Didaftar", className: "status-registered", canRegister: false };
  }
  const remaining = Number(course.seatsRemaining ?? 0);
  if (remaining <= 0) {
    return { label: isEn() ? "Full" : "Penuh", className: "status-full", canRegister: false };
  }
  if (remaining <= 3) {
    return {
      label: isEn() ? `${remaining} seats left` : `Tinggal ${remaining} tempat`,
      className: "status-limited",
      canRegister: true
    };
  }
  return {
    label: isEn() ? `${remaining} seats open` : `${remaining} tempat kosong`,
    className: "status-open",
    canRegister: true
  };
}

function getFilteredCourses() {
  const q = state.search.trim().toLowerCase();
  return state.courses.filter((course) => {
    const matchesCategory = state.category === "semua" || course.category === state.category;
    const matchesFormat = state.format === "semua" || course.format === state.format;
    const matchesSearch =
      q === "" ||
      course.title.toLowerCase().includes(q) ||
      course.code.toLowerCase().includes(q) ||
      course.trainer.toLowerCase().includes(q) ||
      course.category.toLowerCase().includes(q);
    return matchesCategory && matchesFormat && matchesSearch;
  });
}

/* ==========================================================================
   Rendering: Header, Storage & View Switching
   ========================================================================== */
function renderHeaderAndStorage() {
  const user = state.user;
  const isAdmin = Boolean(user && user.role === "admin");

  // Registration counter
  const count = state.myRegistrations.length;
  els.registeredCountBadge.textContent = String(count);
  els.mobileRegisteredCount.textContent = String(count);

  // Auth buttons
  els.openLoginBtn.hidden = Boolean(user);
  els.mobileLoginBtn.hidden = Boolean(user);
  els.userMenu.hidden = !user;
  els.mobileLogoutBtn.hidden = !user;

  if (user) {
    const label = isAdmin ? "Admin Latihan" : `${user.displayName} (${user.staffId})`;
    els.userChipLabel.textContent = label;
    els.userChipLabel.title = label;
  }

  // Admin toggle button
  els.toggleAdminViewBtn.hidden = !isAdmin;
  els.mobileToggleAdminBtn.hidden = !isAdmin;
  const toggleText = state.adminViewActive ? t("nav.staffView") : t("nav.adminPanel");
  els.toggleAdminViewBtn.textContent = toggleText;
  els.mobileToggleAdminBtn.textContent = toggleText;

  // Show/hide workspaces
  els.adminWorkspace.hidden = !(isAdmin && state.adminViewActive);
  els.staffWorkspace.hidden = Boolean(isAdmin && state.adminViewActive);
  els.primaryNav.hidden = Boolean(isAdmin && state.adminViewActive);

  // Storage indicators
  if (state.storage) {
    const isDrive = state.storage.mode === "gdrive";
    els.heroStorageLabel.textContent = isDrive
      ? isEn()
        ? "Organization Google Drive (Active)"
        : "Google Drive Organisasi (Aktif)"
      : isEn()
        ? "Local Server (Google Drive Ready)"
        : "Pelayan Tempatan (Sedia Google Drive)";
    els.heroStorageTag.textContent = isDrive ? "Google Drive" : isEn() ? "Server Storage" : "Storan Pelayan";
    els.footerStorageSummary.textContent = isEn()
      ? `Active storage: ${state.storage.label}`
      : `Storan aktif: ${state.storage.label}`;

    els.adminStorageBadge.textContent = isDrive
      ? isEn()
        ? "Storage: Google Drive Active"
        : "Storan: Google Drive Aktif"
      : isEn()
        ? "Storage: Local Server"
        : "Storan: Pelayan Tempatan";
    els.storageStatusHeading.textContent = state.storage.label;
    els.storageStatusNote.textContent = state.storage.note || "";
    els.storageStatusPill.textContent = isDrive ? "Google Drive" : isEn() ? "Local Mode" : "Mod Tempatan";
    els.storageStatusPill.className = `status-badge ${isDrive ? "status-open" : "status-limited"}`;
  }
}

/* ==========================================================================
   Rendering: Staff View
   ========================================================================== */
function renderUpcomingPanel() {
  const upcoming = state.courses.slice(0, 3);
  if (upcoming.length === 0) {
    els.upcomingList.innerHTML = `<li class="upcoming-item"><div>Tiada sesi kursus dijadualkan buat masa ini.</div></li>`;
    return;
  }

  els.upcomingList.innerHTML = upcoming
    .map((course) => {
      const status = getCourseStatus(course);
      const matCount = (course.materials || []).length;
      return `
        <li class="upcoming-item">
          <div>
            <div class="upcoming-date">${escapeHtml(course.date)} &middot; ${escapeHtml(course.format)}</div>
            <p class="upcoming-title">${escapeHtml(course.title)}</p>
            <div class="upcoming-meta">
              ${course.durationHours} ${isEn() ? "hrs" : "jam"} &middot; ${escapeHtml(status.label)}
              ${matCount > 0 ? `&middot; ${matCount} ${isEn() ? "files" : "bahan"}` : ""}
            </div>
          </div>
          <button
            type="button"
            class="btn btn-quiet upcoming-action"
            data-action="details"
            data-course-id="${escapeHtml(course.id)}"
          >
            ${isEn() ? "Notes &amp; Details" : "Nota &amp; Butiran"}
          </button>
        </li>
      `;
    })
    .join("");
  animateCourseCards();
}

function renderCatalog() {
  const courses = getFilteredCourses();
  const hasFilters =
    state.search.trim() !== "" || state.category !== "semua" || state.format !== "semua";

  els.resetFiltersBtn.hidden = !hasFilters;

  if (courses.length === 0) {
    els.courseGrid.innerHTML = "";
    els.emptyCatalogState.hidden = false;
    els.catalogResultCount.textContent = isEn()
      ? "No courses found for current filters."
      : "Tiada kursus dijumpai bagi tapisan semasa.";
    return;
  }

  els.emptyCatalogState.hidden = true;
  els.catalogResultCount.textContent = isEn()
    ? `Showing ${courses.length} of ${state.courses.length} internal courses.`
    : `Memaparkan ${courses.length} daripada ${state.courses.length} kursus dalaman.`;

  els.courseGrid.innerHTML = courses
    .map((course) => {
      const status = getCourseStatus(course);
      const registered = isRegisteredByCurrentStaff(course.id);
      const matCount = (course.materials || []).length;
      const prog = course.userProgress || {};
      const hasLearning = Boolean(course.hasSelfLearning);

      let primaryButtonHtml = "";
      if (hasLearning) {
        if (prog.passed && prog.certificate) {
          primaryButtonHtml = `
            <button type="button" class="btn btn-primary" data-action="view-cert" data-cert-id="${escapeHtml(prog.certificate.id)}">
              ${isEn() ? "View Certificate" : "Lihat Sijil"} &#10003;
            </button>
          `;
        } else if (prog.percent > 0) {
          primaryButtonHtml = `
            <button type="button" class="btn btn-primary" data-action="learn" data-course-id="${escapeHtml(course.id)}">
              ${isEn() ? "Continue" : "Sambung"} (${prog.percent}%)
            </button>
          `;
        } else {
          primaryButtonHtml = `
            <button type="button" class="btn btn-primary" data-action="learn" data-course-id="${escapeHtml(course.id)}">
              ${isEn() ? "Start Learning" : "Mula Belajar"}
            </button>
          `;
        }
      } else if (registered) {
        primaryButtonHtml = `
          <button type="button" class="btn btn-secondary" data-action="open-my-regs">
            ${isEn() ? "View Registration" : "Lihat Pendaftaran"}
          </button>
        `;
      } else if (!status.canRegister) {
        primaryButtonHtml = `
          <button type="button" class="btn btn-primary" disabled aria-disabled="true">
            ${isEn() ? "Seats Full" : "Tempat Penuh"}
          </button>
        `;
      } else {
        primaryButtonHtml = `
          <button type="button" class="btn btn-primary" data-action="register" data-course-id="${escapeHtml(course.id)}">
            ${isEn() ? "Register Now" : "Daftar Sekarang"}
          </button>
        `;
      }

      const quizBankSuffix =
        course.quizBankCount && course.quizBankCount > course.quizCount
          ? ` (${isEn() ? "bank" : "bank"} ${course.quizBankCount})`
          : "";
      const matLabel = hasLearning
        ? isEn()
          ? `${course.moduleCount} reading modules · ${course.quizCount} quiz Qs${quizBankSuffix} · Cert`
          : `${course.moduleCount} modul bacaan · ${course.quizCount} soalan kuiz${quizBankSuffix} · Sijil`
        : matCount > 0
          ? isEn()
            ? `${matCount} notes / materials available`
            : `${matCount} nota / bahan tersedia`
          : isEn()
            ? "No notes uploaded yet"
            : "Belum ada nota dimuat naik";

      const progressBarHtml = hasLearning
        ? `
          <div class="card-progress-wrap">
            <div class="card-progress-meta">
              <span>${
                prog.passed
                  ? isEn()
                    ? "Quiz Passed & Certificate Issued"
                    : "Lulus Kuiz & Sijil Dikeluarkan"
                  : isEn()
                    ? "Reading Progress"
                    : "Kemajuan Pembacaan"
              }</span>
              <span>${prog.percent || 0}%</span>
            </div>
            <div class="progress-track">
              <div class="progress-fill" style="width: ${prog.percent || 0}%"></div>
            </div>
          </div>
        `
        : "";

      return `
        <article class="course-card">
          <div class="course-card-top">
            <span class="course-code">${escapeHtml(course.code)}</span>
            <span class="status-badge ${prog.passed ? "status-open" : status.className}">
              ${escapeHtml(prog.passed ? (isEn() ? "Completed & Passed" : "Tamat & Lulus") : status.label)}
            </span>
          </div>

          <p class="course-category">${escapeHtml(course.category)}</p>
          <h3 class="course-title">${escapeHtml(course.title)}</h3>
          <p class="course-summary">${escapeHtml(course.summary)}</p>

          <div class="course-materials-chip ${matCount > 0 || hasLearning ? "has-files" : ""}">
            <span aria-hidden="true">${hasLearning ? "&#128214;" : "&#128196;"}</span>
            <span>${escapeHtml(matLabel)}</span>
          </div>

          ${progressBarHtml}

          <dl class="course-details-list">
            <div>
              <dt>${isEn() ? "Date" : "Tarikh"}</dt>
              <dd>${escapeHtml(course.date)}</dd>
            </div>
            <div>
              <dt>Format</dt>
              <dd>${escapeHtml(course.format)}</dd>
            </div>
            <div>
              <dt>${isEn() ? "Duration" : "Tempoh"}</dt>
              <dd>${course.durationHours} ${isEn() ? "Hours" : "Jam"}</dd>
            </div>
            <div>
              <dt>${isEn() ? "Trainer" : "Jurulatih"}</dt>
              <dd>${escapeHtml(course.trainer.split(" (")[0])}</dd>
            </div>
          </dl>

          <div class="course-card-actions">
            <button
              type="button"
              class="btn btn-secondary"
              data-action="details"
              data-course-id="${escapeHtml(course.id)}"
            >
              ${isEn() ? "Notes &amp; Details" : "Nota &amp; Butiran"}
            </button>
            ${primaryButtonHtml}
          </div>
        </article>
      `;
    })
    .join("");
  animateCourseCards();
}

function renderMyRegistrations() {
  if (!state.user) {
    els.myRegsList.innerHTML = `
      <div class="my-regs-empty">
        Sila <strong>Log Masuk</strong> sebagai Kakitangan atau daftar satu kursus untuk melihat
        dan mengurus rekod pendaftaran anda.
      </div>
    `;
    return;
  }

  if (state.myRegistrations.length === 0) {
    els.myRegsList.innerHTML = `
      <div class="my-regs-empty">
        Tiada rekod pendaftaran aktif buat masa ini. Pilih kursus daripada katalog untuk mendaftar.
      </div>
    `;
    return;
  }

  els.myRegsList.innerHTML = state.myRegistrations
    .map((reg) => {
      const course = state.courses.find((c) => c.id === reg.courseId);
      const dateLabel = course ? `${course.date} · ${course.format}` : "Sesi dijadualkan";
      return `
        <div class="reg-record">
          <div>
            <p class="reg-record-title">${escapeHtml(reg.courseCode)} — ${escapeHtml(reg.courseTitle)}</p>
            <p class="reg-record-meta">${escapeHtml(dateLabel)}</p>
            <p class="reg-record-meta">
              Peserta: ${escapeHtml(reg.staffName)} (${escapeHtml(reg.staffId)}) &middot; ${escapeHtml(reg.staffDept)}
            </p>
          </div>
          <button
            type="button"
            class="btn btn-danger-ghost"
            data-action="cancel-reg"
            data-reg-id="${escapeHtml(reg.id)}"
          >
            Batal Pendaftaran
          </button>
        </div>
      `;
    })
    .join("");
  animateCourseCards();
}

/* ==========================================================================
   Rendering: Admin Console
   ========================================================================== */
function renderAdminConsole() {
  if (!state.user || state.user.role !== "admin") return;

  els.adminTotalRegsCount.textContent = String(state.adminRegistrations.length);
  els.adminTotalProgressCount.textContent = String(state.adminProgressRows.length);
  if (els.adminTotalStaffCount) {
    els.adminTotalStaffCount.textContent = String(state.adminStaffList.length);
  }

  // Courses table
  if (state.courses.length === 0) {
    els.adminCoursesTbody.innerHTML = `
      <tr><td colspan="5">Tiada kursus direkodkan. Klik "+ Tambah Kursus" untuk bermula.</td></tr>
    `;
  } else {
    els.adminCoursesTbody.innerHTML = state.courses
      .map((c) => {
        const matCount = (c.materials || []).length;
        return `
          <tr>
            <td>
              <div class="cell-primary">${escapeHtml(c.code)} — ${escapeHtml(c.title)}</div>
              <div class="cell-secondary">
                ${escapeHtml(c.category)} &middot; ${escapeHtml(c.trainer)}
                ${c.hasSelfLearning ? ` &middot; <strong>${c.moduleCount} modul · ${c.quizCount} kuiz</strong>` : ""}
              </div>
            </td>
            <td>
              <div class="cell-primary">${escapeHtml(c.date)}</div>
              <div class="cell-secondary">${escapeHtml(c.format)} &middot; ${c.durationHours} jam</div>
            </td>
            <td>
              <div class="cell-primary">${c.effectiveSeatsTaken} / ${c.seatsTotal}</div>
              <div class="cell-secondary">Baki: ${c.seatsRemaining}</div>
            </td>
            <td>
              <button
                type="button"
                class="btn btn-quiet btn-sm"
                data-admin-action="materials"
                data-course-id="${escapeHtml(c.id)}"
              >
                Urus Bahan (${matCount})
              </button>
            </td>
            <td class="col-actions">
              <div class="row-actions">
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  data-admin-action="content-editor"
                  data-course-id="${escapeHtml(c.id)}"
                >
                  Modul &amp; Kuiz
                </button>
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  data-admin-action="edit-course"
                  data-course-id="${escapeHtml(c.id)}"
                >
                  Edit
                </button>
                <button
                  type="button"
                  class="btn btn-danger-ghost"
                  data-admin-action="delete-course"
                  data-course-id="${escapeHtml(c.id)}"
                >
                  Padam
                </button>
              </div>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  // Course filter options for participants tab
  const currentFilter = state.adminRegFilterCourse;
  els.adminRegCourseFilter.innerHTML =
    `<option value="semua">Semua Kursus (${state.adminRegistrations.length})</option>` +
    state.courses
      .map(
        (c) =>
          `<option value="${escapeHtml(c.id)}" ${c.id === currentFilter ? "selected" : ""}>${escapeHtml(
            c.code
          )} — ${escapeHtml(c.title)}</option>`
      )
      .join("");

  // Participants table
  const filteredRegs = state.adminRegistrations.filter(
    (r) => currentFilter === "semua" || r.courseId === currentFilter
  );

  if (filteredRegs.length === 0) {
    els.adminRegsTbody.innerHTML = `
      <tr><td colspan="5">Tiada peserta berdaftar bagi pilihan ini.</td></tr>
    `;
  } else {
    els.adminRegsTbody.innerHTML = filteredRegs
      .map(
        (r) => `
        <tr>
          <td>
            <div class="cell-primary">${escapeHtml(r.staffName)}</div>
            <div class="cell-secondary">ID: ${escapeHtml(r.staffId)}</div>
          </td>
          <td>
            <div class="cell-primary">${escapeHtml(r.staffDept)}</div>
            <div class="cell-secondary">${escapeHtml(r.staffEmail)}</div>
          </td>
          <td>
            <div class="cell-primary">${escapeHtml(r.courseCode)}</div>
            <div class="cell-secondary">${escapeHtml(r.courseTitle)}</div>
          </td>
          <td>${escapeHtml(r.supervisorEmail)}</td>
          <td class="col-actions">
            <button
              type="button"
              class="btn btn-danger-ghost"
              data-action="cancel-reg"
              data-reg-id="${escapeHtml(r.id)}"
            >
              Batal
            </button>
          </td>
        </tr>
      `
      )
      .join("");
  }

  // Course filter options for progress tab
  const currentProgCourse = state.adminProgCourseFilter;
  els.adminProgCourseFilter.innerHTML =
    `<option value="semua">Semua Kursus (${state.adminProgressRows.length})</option>` +
    state.courses
      .filter((c) => c.hasSelfLearning)
      .map(
        (c) =>
          `<option value="${escapeHtml(c.id)}" ${c.id === currentProgCourse ? "selected" : ""}>${escapeHtml(
            c.code
          )} — ${escapeHtml(c.title)}</option>`
      )
      .join("");

  // Progress & certificates table
  const filteredProg = state.adminProgressRows.filter((r) => {
    const matchCourse = currentProgCourse === "semua" || r.courseId === currentProgCourse;
    const matchStatus =
      state.adminProgStatusFilter === "semua" ||
      (state.adminProgStatusFilter === "passed" && r.passed) ||
      (state.adminProgStatusFilter === "in_progress" && !r.passed);
    return matchCourse && matchStatus;
  });

  if (filteredProg.length === 0) {
    els.adminProgressTbody.innerHTML = `
      <tr><td colspan="5">Tiada rekod kemajuan pembelajaran bagi tapisan semasa.</td></tr>
    `;
  } else {
    els.adminProgressTbody.innerHTML = filteredProg
      .map(
        (r) => `
        <tr>
          <td>
            <div class="cell-primary">${escapeHtml(r.staffName)}</div>
            <div class="cell-secondary">ID: ${escapeHtml(r.staffId)} &middot; ${escapeHtml(r.staffDept)}</div>
          </td>
          <td>
            <div class="cell-primary">${escapeHtml(r.courseCode)}</div>
            <div class="cell-secondary">${escapeHtml(r.courseTitle)} (${r.durationHours} jam)</div>
          </td>
          <td>
            <div class="cell-primary">${r.completedModules} / ${r.totalModules} modul (${r.percent}%)</div>
            <div class="progress-track" style="margin-top: 0.35rem; max-width: 140px;">
              <div class="progress-fill" style="width: ${r.percent}%"></div>
            </div>
          </td>
          <td>
            <div class="cell-primary">${r.attempts} cubaan</div>
            <div class="cell-secondary">Markah terbaik: ${r.bestScore === null ? "—" : `${r.bestScore}%`}</div>
          </td>
          <td>
            ${
              r.passed && r.certificateId
                ? `<div class="row-actions">
                    <span class="status-badge status-open">Lulus</span>
                    <button type="button" class="btn btn-secondary btn-sm" data-admin-action="view-cert" data-cert-id="${escapeHtml(r.certificateId)}">
                      ${escapeHtml(r.certificateId)}
                    </button>
                   </div>`
                : `<span class="status-badge status-limited">Sedang Belajar</span>`
            }
          </td>
        </tr>
      `
      )
      .join("");
  }

  // Staff directory table
  if (els.adminStaffTbody) {
    if (state.adminStaffList.length === 0) {
      els.adminStaffTbody.innerHTML = `
        <tr><td colspan="5">Belum ada kakitangan didaftarkan. Klik <strong>+ Daftar Kakitangan</strong> atau <strong>Import Pukal</strong> untuk menambah senarai rasmi SPD.</td></tr>
      `;
    } else {
      els.adminStaffTbody.innerHTML = state.adminStaffList
        .map(
          (s) => `
          <tr>
            <td>
              <div class="cell-primary">${escapeHtml(s.name)}</div>
              <div class="cell-secondary">ID: <strong>${escapeHtml(s.staffId)}</strong></div>
            </td>
            <td>
              <div class="cell-primary">${escapeHtml(s.dept || "Seksyen Penawanan Data")}</div>
              <div class="cell-secondary">${escapeHtml(s.email || "Tiada e-mel direkodkan")}</div>
            </td>
            <td>
              ${
                s.mustChangePassword
                  ? `<span class="status-badge status-limited">Sementara (Wajib Tukar)</span>`
                  : s.hasPin
                    ? `<span class="status-badge status-open">Kata Laluan Peribadi</span>`
                    : `<span class="status-badge status-limited">ID Sahaja</span>`
              }
            </td>
            <td>
              ${
                s.active
                  ? `<span class="status-badge status-open">Aktif</span>`
                  : `<span class="status-badge status-full">Nyahaktif</span>`
              }
            </td>
            <td class="col-actions">
              <div class="row-actions">
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  data-admin-staff-action="reset-password"
                  data-staff-rec-id="${escapeHtml(s.id)}"
                >
                  Reset PW
                </button>
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  data-admin-staff-action="edit"
                  data-staff-rec-id="${escapeHtml(s.id)}"
                >
                  Edit
                </button>
                <button
                  type="button"
                  class="btn btn-quiet btn-sm"
                  data-admin-staff-action="toggle-active"
                  data-staff-rec-id="${escapeHtml(s.id)}"
                >
                  ${s.active ? "Nyahaktif" : "Aktifkan"}
                </button>
                <button
                  type="button"
                  class="btn btn-danger-ghost"
                  data-admin-staff-action="delete"
                  data-staff-rec-id="${escapeHtml(s.id)}"
                >
                  Padam
                </button>
              </div>
            </td>
          </tr>
        `
        )
        .join("");
    }
  }

  // Re-render materials modal if open
  if (els.materialsManagerDialog.open && state.activeMaterialsCourseId) {
    renderAdminMaterialsList(state.activeMaterialsCourseId);
  }
}

function renderAdminMaterialsList(courseId) {
  const course = state.courses.find((c) => c.id === courseId);
  if (!course) return;
  const mats = course.materials || [];

  if (mats.length === 0) {
    els.adminMaterialsList.innerHTML = `
      <div class="materials-empty">Belum ada nota atau pautan dimuat naik bagi kursus ini.</div>
    `;
    return;
  }

  els.adminMaterialsList.innerHTML = mats
    .map((m) => {
      const isFile = m.type === "file";
      const meta = isFile
        ? `Fail: ${m.fileName} (${formatBytes(m.sizeBytes)}) · ${m.storageProvider === "gdrive" ? "Google Drive" : "Pelayan"}`
        : `Pautan Luar: ${m.url}`;
      const actionLink = isFile
        ? `<a class="btn btn-secondary btn-sm" href="/api/materials/${encodeURIComponent(m.id)}/download">Muat Turun</a>`
        : `<a class="btn btn-secondary btn-sm" href="${escapeHtml(m.url)}" target="_blank" rel="noopener noreferrer">Buka</a>`;

      return `
        <div class="material-item">
          <div class="material-info">
            <p class="material-title">${escapeHtml(m.title)}</p>
            <p class="material-meta">${escapeHtml(meta)}</p>
            ${m.description ? `<p class="material-meta">${escapeHtml(m.description)}</p>` : ""}
          </div>
          <div class="material-actions">
            ${actionLink}
            <button
              type="button"
              class="btn btn-danger-ghost"
              data-admin-action="delete-material"
              data-course-id="${escapeHtml(course.id)}"
              data-material-id="${escapeHtml(m.id)}"
            >
              Padam
            </button>
          </div>
        </div>
      `;
    })
    .join("");
  animateCourseCards();
}

function renderMyLearningDashboard() {
  if (!state.user) {
    els.myLearningStats.hidden = true;
    els.myLearningBody.innerHTML = `
      <div class="learning-guest-banner">
        <p>
          ${
            isEn()
              ? "<strong>Sign in as Staff</strong> to view your active courses, resume module reading from where you left off, and download earned certificates."
              : "<strong>Log masuk sebagai Kakitangan</strong> untuk melihat senarai kursus yang sedang anda ikuti, sambung pembacaan modul dari tempat terakhir, dan muat turun sijil yang telah diperoleh."
          }
        </p>
        <button type="button" class="btn btn-primary btn-sm" data-mylearn-action="login">
          ${isEn() ? "Staff Sign In" : "Log Masuk Kakitangan"}
        </button>
      </div>
    `;
    return;
  }

  const selfLearningCourses = state.courses.filter((c) => c.hasSelfLearning);
  const inProgress = selfLearningCourses.filter((c) => {
    const p = c.userProgress || {};
    return !p.passed && ((p.percent || 0) > 0 || (p.attempts || 0) > 0);
  });
  const completed = selfLearningCourses.filter((c) => (c.userProgress || {}).passed);
  const certs = completed.filter((c) => (c.userProgress || {}).certificate);
  const totalHours = completed.reduce((acc, c) => acc + (Number(c.durationHours) || 0), 0);

  els.myLearningStats.hidden = false;
  els.statInProgress.textContent = String(inProgress.length);
  els.statCompleted.textContent = String(completed.length);
  els.statCertificates.textContent = String(certs.length);
  if (els.statHours) {
    els.statHours.textContent = `${totalHours} / 24 ${isEn() ? "hrs" : "jam"}`;
  }

  if (inProgress.length === 0 && completed.length === 0) {
    const quickPick = selfLearningCourses.slice(0, 2);
    els.myLearningBody.innerHTML = `
      <div class="learning-guest-banner">
        <p>
          ${
            isEn()
              ? "You haven't started any reading courses yet. Pick any course marked <strong>Start Learning</strong> in the catalog below to begin tracking your progress."
              : "Anda belum memulakan sebarang kursus pembacaan. Pilih mana-mana kursus bertanda <strong>Mula Belajar</strong> dalam katalog di bawah untuk mula menjejak kemajuan anda."
          }
        </p>
        ${
          quickPick.length > 0
            ? `<button type="button" class="btn btn-primary btn-sm" data-action="learn" data-course-id="${escapeHtml(quickPick[0].id)}">${isEn() ? "Start" : "Mula"}: ${escapeHtml(quickPick[0].code)}</button>`
            : `<a class="btn btn-primary btn-sm" href="#katalog">${isEn() ? "Choose Course" : "Pilih Kursus"}</a>`
        }
      </div>
    `;
    return;
  }

  let html = "";

  if (inProgress.length > 0) {
    html += `
      <h3 class="learning-subhead">Sedang Diikuti (${inProgress.length})</h3>
      <div class="in-progress-grid">
        ${inProgress
          .map((c) => {
            const p = c.userProgress || {};
            const doneMods = (p.completedModuleIds || []).length;
            const readyQuiz = Boolean(p.canTakeQuiz);
            const btnLabel = readyQuiz ? "Jawab Kuiz Sekarang" : "Sambung Belajar &rarr;";
            const hint = readyQuiz
              ? `Semua ${c.moduleCount} modul selesai · Sedia untuk kuiz (${p.passScore}% lulus)`
              : `${doneMods} daripada ${c.moduleCount} modul selesai dibaca`;
            return `
              <article class="progress-course-card">
                <div class="progress-course-top">
                  <span class="course-code">${escapeHtml(c.code)} &middot; ${escapeHtml(c.category)}</span>
                  <span class="status-badge ${readyQuiz ? "status-registered" : "status-limited"}">
                    ${readyQuiz ? "Sedia Kuiz" : `${p.percent || 0}% Selesai`}
                  </span>
                </div>
                <h4 class="progress-course-title">${escapeHtml(c.title)}</h4>
                <div class="progress-track">
                  <div class="progress-fill" style="width: ${p.percent || 0}%"></div>
                </div>
                <div class="progress-course-footer">
                  <span class="progress-course-hint">${escapeHtml(hint)}</span>
                  <button type="button" class="btn btn-primary btn-sm" data-action="learn" data-course-id="${escapeHtml(c.id)}">
                    ${btnLabel}
                  </button>
                </div>
              </article>
            `;
          })
          .join("")}
      </div>
    `;
  }

  if (completed.length > 0) {
    html += `
      <h3 class="learning-subhead">Tamat &amp; Bersijil (${completed.length})</h3>
      <div class="in-progress-grid">
        ${completed
          .map((c) => {
            const p = c.userProgress || {};
            const cert = p.certificate;
            return `
              <article class="progress-course-card">
                <div class="progress-course-top">
                  <span class="course-code">${escapeHtml(c.code)} &middot; ${escapeHtml(c.category)}</span>
                  <span class="status-badge status-open">Lulus (${p.bestScore ?? 100}%)</span>
                </div>
                <h4 class="progress-course-title">${escapeHtml(c.title)}</h4>
                <div class="progress-course-footer">
                  <span class="progress-course-hint">
                    ${cert ? `No. Sijil: ${escapeHtml(cert.id)}` : "Tamat kursus"}
                  </span>
                  <div class="row-actions">
                    <button type="button" class="btn btn-secondary btn-sm" data-action="learn" data-course-id="${escapeHtml(c.id)}">
                      Semak Nota
                    </button>
                    ${
                      cert
                        ? `<button type="button" class="btn btn-primary btn-sm" data-action="view-cert" data-cert-id="${escapeHtml(cert.id)}">Lihat Sijil &#10003;</button>`
                        : ""
                    }
                  </div>
                </div>
              </article>
            `;
          })
          .join("")}
      </div>
    `;
  }

  els.myLearningBody.innerHTML = html;
}

function renderAll() {
  renderHeaderAndStorage();
  renderMyLearningDashboard();
  renderUpcomingPanel();
  renderCatalog();
  renderMyRegistrations();
  renderAdminConsole();
}

/* ==========================================================================
   Modal Flows
   ========================================================================== */
function openLoginModal(defaultRole = "staff") {
  els.staffLoginError.hidden = true;
  els.adminLoginError.hidden = true;
  els.staffLoginForm.reset();
  els.adminLoginForm.reset();
  els.defaultAdminNotice.hidden = !state.usingDefaultAdminPass;
  switchLoginRoleTab(defaultRole);
  els.loginDialog.showModal();
}

function switchLoginRoleTab(role) {
  document.querySelectorAll("[data-login-role]").forEach((btn) => {
    const active = btn.dataset.loginRole === role;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-selected", String(active));
  });
  els.staffLoginForm.hidden = role !== "staff";
  els.adminLoginForm.hidden = role !== "admin";
}

function openDetailsModal(courseId) {
  const course = state.courses.find((c) => c.id === courseId);
  if (!course) return;

  const status = getCourseStatus(course);
  const mats = course.materials || [];

  const materialsHtml =
    mats.length === 0
      ? `<div class="materials-empty">Belum ada nota atau bahan rujukan dimuat naik oleh Admin bagi kursus ini.</div>`
      : `<div class="materials-list">
          ${mats
            .map((m) => {
              const isFile = m.type === "file";
              const meta = isFile
                ? `${m.fileName} (${formatBytes(m.sizeBytes)})`
                : "Pautan rujukan luar";
              const btn = isFile
                ? `<a class="btn btn-secondary btn-sm" href="/api/materials/${encodeURIComponent(m.id)}/download">Muat Turun</a>`
                : `<a class="btn btn-secondary btn-sm" href="${escapeHtml(m.url)}" target="_blank" rel="noopener noreferrer">Buka Pautan</a>`;
              return `
                <div class="material-item">
                  <div class="material-info">
                    <p class="material-title">${escapeHtml(m.title)}</p>
                    <p class="material-meta">${escapeHtml(meta)}${m.description ? ` — ${escapeHtml(m.description)}` : ""}</p>
                  </div>
                  <div class="material-actions">${btn}</div>
                </div>
              `;
            })
            .join("")}
        </div>`;

  els.detailsCourseCode.textContent = `${course.code} · ${course.category}`;
  els.detailsModalTitle.textContent = course.title;

  els.detailsModalBody.innerHTML = `
    <p>${escapeHtml(course.summary)}</p>

    <dl class="details-meta-grid">
      <div>
        <dt>Tarikh &amp; Masa</dt>
        <dd>${escapeHtml(course.date)}<br />${escapeHtml(course.time)}</dd>
      </div>
      <div>
        <dt>Format &amp; Lokasi</dt>
        <dd>${escapeHtml(course.format)}<br />${escapeHtml(course.location)}</dd>
      </div>
      <div>
        <dt>Jurulatih</dt>
        <dd>${escapeHtml(course.trainer)}</dd>
      </div>
      <div>
        <dt>Status Tempat</dt>
        <dd>${escapeHtml(status.label)} (${course.durationHours} jam latihan)</dd>
      </div>
    </dl>

    <div>
      <strong>Prasyarat:</strong> ${escapeHtml(course.prerequisite)}
    </div>

    <div>
      <strong>Objektif Pembelajaran:</strong>
      <ul class="details-objectives">
        ${(course.objectives || []).map((obj) => `<li>${escapeHtml(obj)}</li>`).join("")}
      </ul>
    </div>

    <div class="details-materials-block">
      <h3>Nota &amp; Bahan Kursus (${mats.length})</h3>
      ${materialsHtml}
    </div>
  `;

  els.detailsRegisterBtn.dataset.courseId = course.id;
  if (isRegisteredByCurrentStaff(course.id)) {
    els.detailsRegisterBtn.textContent = "Telah Didaftar";
    els.detailsRegisterBtn.disabled = true;
  } else if (!status.canRegister) {
    els.detailsRegisterBtn.textContent = "Tempat Penuh";
    els.detailsRegisterBtn.disabled = true;
  } else {
    els.detailsRegisterBtn.textContent = "Daftar Kursus Ini";
    els.detailsRegisterBtn.disabled = false;
  }

  els.detailsDialog.showModal();
}

function clearRegFormErrors() {
  [
    "staffNameError",
    "staffIdError",
    "staffEmailError",
    "staffDeptError",
    "supervisorEmailError",
    "confirmAttendanceError"
  ].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.textContent = "";
  });

  els.registrationForm
    .querySelectorAll("[aria-invalid='true']")
    .forEach((input) => input.removeAttribute("aria-invalid"));

  els.regFormAlert.hidden = true;
  els.regFormAlert.textContent = "";
}

function setFieldError(inputId, errorId, message) {
  const input = document.getElementById(inputId);
  const err = document.getElementById(errorId);
  if (input) input.setAttribute("aria-invalid", "true");
  if (err) err.textContent = message;
}

function openRegistrationModal(courseId) {
  const course = state.courses.find((c) => c.id === courseId);
  if (!course) return;

  clearRegFormErrors();
  els.registrationForm.reset();
  els.registrationForm.hidden = false;
  els.regSuccessView.hidden = true;

  // Isi automatik jika kakitangan sudah log masuk
  if (state.user && state.user.role === "staff") {
    document.getElementById("staffName").value = state.user.displayName || "";
    document.getElementById("staffId").value = state.user.staffId || "";
    document.getElementById("staffEmail").value = state.user.staffEmail || "";
    if (state.user.staffDept) {
      document.getElementById("staffDept").value = state.user.staffDept;
    }
  }

  els.regCourseId.value = course.id;
  els.regCourseCode.textContent = `${course.code} · ${course.category}`;
  els.regModalTitle.textContent = `Daftar: ${course.title}`;
  els.regCourseSummary.innerHTML = `
    <strong>${escapeHtml(course.date)}</strong> (${escapeHtml(course.time)}) &middot;
    ${escapeHtml(course.format)} &middot; ${course.durationHours} jam latihan
  `;

  els.registrationDialog.showModal();
  document.getElementById("staffName").focus();
}

function openCourseEditorModal(course = null) {
  els.courseEditorError.hidden = true;
  els.courseEditorForm.reset();

  if (course) {
    els.courseEditorTitle.textContent = `Edit Kursus: ${course.code}`;
    document.getElementById("editCourseId").value = course.id;
    document.getElementById("editCourseCode").value = course.code;
    document.getElementById("editCourseCategory").value = course.category;
    document.getElementById("editCourseTitle").value = course.title;
    document.getElementById("editCourseFormat").value = course.format;
    document.getElementById("editCourseDate").value = course.date;
    document.getElementById("editCourseTime").value = course.time;
    document.getElementById("editCourseLocation").value = course.location;
    document.getElementById("editCourseHours").value = course.durationHours;
    document.getElementById("editCourseSeats").value = course.seatsTotal;
    document.getElementById("editCourseTrainer").value = course.trainer;
    document.getElementById("editCoursePrereq").value = course.prerequisite || "";
    document.getElementById("editCourseSummary").value = course.summary;
    document.getElementById("editCourseObjectives").value = (course.objectives || []).join("\n");
  } else {
    els.courseEditorTitle.textContent = "Tambah Kursus Baharu";
    document.getElementById("editCourseId").value = "";
  }

  els.courseEditorDialog.showModal();
}

function openMaterialsManagerModal(courseId) {
  const course = state.courses.find((c) => c.id === courseId);
  if (!course) return;

  state.activeMaterialsCourseId = course.id;
  els.materialsCourseCode.textContent = `${course.code} · ${course.category}`;
  els.materialsModalTitle.textContent = `Bahan: ${course.title}`;
  els.uploadFileForm.reset();
  els.addLinkForm.reset();
  els.uploadFileError.hidden = true;
  els.addLinkError.hidden = true;
  switchMaterialTab("file");
  renderAdminMaterialsList(course.id);
  els.materialsManagerDialog.showModal();
}

function switchMaterialTab(tabName) {
  document.querySelectorAll("[data-mat-tab]").forEach((btn) => {
    const active = btn.dataset.matTab === tabName;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-selected", String(active));
  });
  els.uploadFileForm.hidden = tabName !== "file";
  els.addLinkForm.hidden = tabName !== "link";
}

function switchAdminTab(tabName) {
  state.adminActiveTab = tabName;
  document.querySelectorAll("[data-admin-tab]").forEach((btn) => {
    const active = btn.dataset.adminTab === tabName;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-selected", String(active));
  });
  els.adminTabCourses.hidden = tabName !== "courses";
  els.adminTabParticipants.hidden = tabName !== "participants";
  els.adminTabProgress.hidden = tabName !== "progress";
  if (els.adminTabStaff) els.adminTabStaff.hidden = tabName !== "staff";
  els.adminTabStorage.hidden = tabName !== "storage";
}

/* ==========================================================================
   Form Submit & Action Handlers
   ========================================================================== */
async function handleStaffLogin(event) {
  event.preventDefault();
  els.staffLoginError.hidden = true;
  const staffId = document.getElementById("loginStaffId").value.trim();
  const pin = document.getElementById("loginStaffPin").value;

  try {
    const res = await apiFetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role: "staff", staffId, pin })
    });
    els.loginDialog.close();
    await refreshBootstrap();
    const displayName = (res.user && res.user.displayName) || staffId;
    if (res.user && res.user.mustChangePassword) {
      showToast(
        isEn()
          ? `Welcome, ${displayName}. Please set your new password.`
          : `Selamat datang, ${displayName}. Sila tukar kata laluan baharu anda.`
      );
      openChangePasswordModal();
      return;
    }
    showToast(isEn() ? `Welcome, ${displayName}.` : `Selamat datang, ${displayName}.`);
    if (state.pendingLearnCourseId) {
      const targetId = state.pendingLearnCourseId;
      state.pendingLearnCourseId = null;
      openLearningModal(targetId);
    }
  } catch (err) {
    els.staffLoginError.textContent = err.message;
    els.staffLoginError.hidden = false;
  }
}

/* ==========================================================================
   Admin Staff Directory (Senarai Kakitangan Rasmi SPD)
   ========================================================================== */
function openStaffEditorModal(staffObj) {
  els.staffEditorForm.reset();
  els.staffEditorError.hidden = true;
  const isEdit = Boolean(staffObj);
  els.staffEditorTitle.textContent = isEdit ? "Kemaskini Kakitangan" : "Daftar Kakitangan Baharu";
  els.saveStaffBtn.textContent = isEdit ? "Simpan Perubahan" : "Daftar & Jana Kredensial";
  document.getElementById("editStaffRecId").value = isEdit ? staffObj.id : "";
  document.getElementById("editStaffId").value = isEdit ? staffObj.staffId : "";
  document.getElementById("editStaffName").value = isEdit ? staffObj.name : "";
  document.getElementById("editStaffEmail").value = isEdit ? staffObj.email || "" : "";
  document.getElementById("editStaffDept").value = isEdit
    ? staffObj.dept || "Seksyen Penawanan Data"
    : "Seksyen Penawanan Data";
  document.getElementById("editStaffPin").value = "";
  document.getElementById("editStaffActive").checked = isEdit ? Boolean(staffObj.active) : true;
  const clearPinWrap = document.getElementById("editStaffClearPinWrap");
  const clearPinBox = document.getElementById("editStaffClearPin");
  const pinLabel = document.getElementById("editStaffPinLabel");
  if (isEdit && staffObj.hasPin) {
    clearPinWrap.hidden = false;
    clearPinBox.checked = false;
    pinLabel.textContent = "Tukar Kata Laluan (Biarkan kosong untuk kekalkan kata laluan sedia ada)";
  } else {
    clearPinWrap.hidden = true;
    clearPinBox.checked = false;
    pinLabel.textContent = "Kata Laluan Sementara (Auto-jana jika dikosongkan)";
  }
  els.staffEditorDialog.showModal();
  document.getElementById("editStaffName").focus();
}

function openStaffCredentialsModal(rows) {
  if (!rows || rows.length === 0 || !els.staffCredentialsDialog) return;
  state.lastGeneratedCredentials = rows;
  els.staffCredentialsTbody.innerHTML = rows
    .map(
      (r) => `
      <tr>
        <td><div class="cell-primary">${escapeHtml(r.name)}</div></td>
        <td><code>${escapeHtml(r.staffId)}</code></td>
        <td><strong><code>${escapeHtml(r.tempPassword)}</code></strong></td>
      </tr>
    `
    )
    .join("");
  els.staffCredentialsDialog.showModal();
}

async function handleSaveStaff(event) {
  event.preventDefault();
  els.staffEditorError.hidden = true;
  const recId = document.getElementById("editStaffRecId").value.trim();
  const payload = {
    staffId: document.getElementById("editStaffId").value.trim(),
    name: document.getElementById("editStaffName").value.trim(),
    email: document.getElementById("editStaffEmail").value.trim(),
    dept: document.getElementById("editStaffDept").value.trim(),
    pin: document.getElementById("editStaffPin").value.trim(),
    clearPin: document.getElementById("editStaffClearPin").checked,
    active: document.getElementById("editStaffActive").checked
  };

  els.saveStaffBtn.disabled = true;
  try {
    let createdCred = null;
    if (recId) {
      await apiFetch(`/api/admin/staff/${encodeURIComponent(recId)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      showToast("Maklumat kakitangan telah dikemaskini.");
    } else {
      const res = await apiFetch("/api/admin/staff", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const finalId = (res.staff && res.staff.staffId) || payload.staffId;
      showToast(`Kakitangan ${finalId} berjaya didaftarkan.`);
      if (res.staff && res.tempPassword) {
        createdCred = {
          name: res.staff.name,
          staffId: res.staff.staffId,
          tempPassword: res.tempPassword
        };
      }
    }
    els.staffEditorDialog.close();
    await refreshBootstrap();
    if (createdCred) {
      openStaffCredentialsModal([createdCred]);
    }
  } catch (err) {
    els.staffEditorError.textContent = err.message;
    els.staffEditorError.hidden = false;
  } finally {
    els.saveStaffBtn.disabled = false;
  }
}

async function handleResetStaffPassword(recId) {
  const rec = state.adminStaffList.find((s) => s.id === recId);
  if (!rec) return;
  if (!window.confirm(`Jana semula kata laluan sementara untuk ${rec.name} (${rec.staffId})?`)) {
    return;
  }
  try {
    const res = await apiFetch(`/api/admin/staff/${encodeURIComponent(recId)}/reset-password`, {
      method: "POST"
    });
    await refreshBootstrap();
    if (res.staff && res.tempPassword) {
      openStaffCredentialsModal([
        {
          name: res.staff.name,
          staffId: res.staff.staffId,
          tempPassword: res.tempPassword
        }
      ]);
    }
    showToast(`Kata laluan sementara baharu dijana untuk ${rec.staffId}.`);
  } catch (err) {
    showToast(err.message);
  }
}

function openChangePasswordModal() {
  if (!els.changePasswordDialog || els.changePasswordDialog.open) return;
  els.changePasswordForm.reset();
  els.changePasswordError.hidden = true;
  els.changePasswordDialog.showModal();
  const currInput = document.getElementById("cpCurrentPassword");
  if (currInput) currInput.focus();
}

async function handleChangePasswordSubmit(event) {
  event.preventDefault();
  els.changePasswordError.hidden = true;
  const currentPassword = document.getElementById("cpCurrentPassword").value;
  const newPassword = document.getElementById("cpNewPassword").value;
  const confirmPassword = document.getElementById("cpConfirmPassword").value;

  els.cpSubmitBtn.disabled = true;
  try {
    await apiFetch("/api/auth/change-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ currentPassword, newPassword, confirmPassword })
    });
    if (state.user) {
      state.user.mustChangePassword = false;
    }
    els.changePasswordDialog.close();
    await refreshBootstrap();
    showToast(
      isEn()
        ? "New password saved successfully. Welcome to the portal!"
        : "Kata laluan baharu berjaya disimpan. Selamat datang ke portal!"
    );
    if (state.pendingLearnCourseId) {
      const targetId = state.pendingLearnCourseId;
      state.pendingLearnCourseId = null;
      openLearningModal(targetId);
    }
  } catch (err) {
    els.changePasswordError.textContent = err.message;
    els.changePasswordError.hidden = false;
  } finally {
    els.cpSubmitBtn.disabled = false;
  }
}

async function handleToggleStaffActive(recId) {
  const rec = state.adminStaffList.find((s) => s.id === recId);
  if (!rec) return;
  try {
    await apiFetch(`/api/admin/staff/${encodeURIComponent(recId)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ active: !rec.active })
    });
    await refreshBootstrap();
    showToast(rec.active ? `Akaun ${rec.staffId} dinyahaktifkan.` : `Akaun ${rec.staffId} diaktifkan semula.`);
  } catch (err) {
    showToast(err.message);
  }
}

async function handleDeleteStaff(recId) {
  const rec = state.adminStaffList.find((s) => s.id === recId);
  if (!rec) return;
  if (!window.confirm(`Padam kakitangan ${rec.staffId} (${rec.name}) daripada senarai rasmi?`)) {
    return;
  }
  try {
    await apiFetch(`/api/admin/staff/${encodeURIComponent(recId)}`, { method: "DELETE" });
    await refreshBootstrap();
    showToast(`Rekod kakitangan ${rec.staffId} telah dipadam.`);
  } catch (err) {
    showToast(err.message);
  }
}

function openStaffBulkModal() {
  els.staffBulkForm.reset();
  els.staffBulkError.hidden = true;
  document.getElementById("bulkStaffDept").value = "Seksyen Penawanan Data";
  els.staffBulkDialog.showModal();
  document.getElementById("bulkStaffLines").focus();
}

async function handleBulkStaffImport(event) {
  event.preventDefault();
  els.staffBulkError.hidden = true;
  const lines = document.getElementById("bulkStaffLines").value;
  const defaultDept = document.getElementById("bulkStaffDept").value.trim() || "Seksyen Penawanan Data";

  els.submitStaffBulkBtn.disabled = true;
  try {
    const res = await apiFetch("/api/admin/staff/bulk", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lines, defaultDept })
    });
    els.staffBulkDialog.close();
    await refreshBootstrap();
    showToast(
      `Import selesai: ${res.added} kakitangan ditambah${res.skipped ? `, ${res.skipped} baris dilangkau` : ""}.`
    );
    if (Array.isArray(res.created) && res.created.length > 0) {
      openStaffCredentialsModal(res.created);
    }
  } catch (err) {
    els.staffBulkError.textContent = err.message;
    els.staffBulkError.hidden = false;
  } finally {
    els.submitStaffBulkBtn.disabled = false;
  }
}

async function handleAdminLogin(event) {
  event.preventDefault();
  els.adminLoginError.hidden = true;
  const username = document.getElementById("loginAdminUser").value.trim();
  const password = document.getElementById("loginAdminPass").value;

  try {
    await apiFetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role: "admin", username, password })
    });
    els.loginDialog.close();
    state.adminViewActive = true;
    await refreshBootstrap();
    showToast("Berjaya log masuk ke Panel Admin.");
  } catch (err) {
    els.adminLoginError.textContent = err.message;
    els.adminLoginError.hidden = false;
  }
}

async function handleLogout() {
  try {
    await apiFetch("/api/auth/logout", { method: "POST" });
  } catch {
    // Abaikan ralat rangkaian semasa log keluar
  }
  state.adminViewActive = false;
  await refreshBootstrap();
  showToast("Anda telah log keluar.");
}

async function handleRegistrationSubmit(event) {
  event.preventDefault();
  clearRegFormErrors();

  const courseId = els.regCourseId.value;
  const staffName = document.getElementById("staffName").value.trim();
  const staffId = document.getElementById("staffId").value.trim();
  const staffEmail = document.getElementById("staffEmail").value.trim();
  const staffDept = document.getElementById("staffDept").value;
  const supervisorEmail = document.getElementById("supervisorEmail").value.trim();
  const confirmAttendance = document.getElementById("confirmAttendance").checked;

  let firstInvalidId = null;
  if (staffName.length < 3) {
    setFieldError("staffName", "staffNameError", "Sila masukkan nama penuh anda (sekurang-kurangnya 3 aksara).");
    firstInvalidId = firstInvalidId || "staffName";
  }
  if (staffId.length < 3) {
    setFieldError("staffId", "staffIdError", "Sila masukkan ID kakitangan yang sah.");
    firstInvalidId = firstInvalidId || "staffId";
  }
  if (!isValidEmail(staffEmail)) {
    setFieldError("staffEmail", "staffEmailError", "Sila masukkan alamat e-mel rasmi yang sah.");
    firstInvalidId = firstInvalidId || "staffEmail";
  }
  if (!staffDept) {
    setFieldError("staffDept", "staffDeptError", "Sila pilih jabatan atau unit anda.");
    firstInvalidId = firstInvalidId || "staffDept";
  }
  if (!isValidEmail(supervisorEmail)) {
    setFieldError("supervisorEmail", "supervisorEmailError", "Sila masukkan alamat e-mel penyelia yang sah.");
    firstInvalidId = firstInvalidId || "supervisorEmail";
  }
  if (!confirmAttendance) {
    setFieldError("confirmAttendance", "confirmAttendanceError", "Sila tandakan pengesahan kehadiran sebelum menghantar.");
    firstInvalidId = firstInvalidId || "confirmAttendance";
  }

  if (firstInvalidId) {
    document.getElementById(firstInvalidId).focus();
    return;
  }

  try {
    const res = await apiFetch("/api/registrations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        courseId,
        staffName,
        staffId,
        staffEmail,
        staffDept,
        supervisorEmail
      })
    });
    await refreshBootstrap();

    const reg = res.registration;
    els.registrationForm.hidden = true;
    els.regSuccessView.hidden = false;
    els.regSuccessMessage.textContent = `Pendaftaran ${reg.staffName} (${reg.staffId}) untuk kursus ${reg.courseCode} — ${reg.courseTitle} telah disimpan dalam sistem.`;
  } catch (err) {
    els.regFormAlert.textContent = err.message;
    els.regFormAlert.hidden = false;
  }
}

async function handleCancelRegistration(regId) {
  try {
    await apiFetch(`/api/registrations/${encodeURIComponent(regId)}`, { method: "DELETE" });
    await refreshBootstrap();
    showToast("Pendaftaran telah dibatalkan.");
  } catch (err) {
    showToast(err.message);
  }
}

async function handleSaveCourse(event) {
  event.preventDefault();
  els.courseEditorError.hidden = true;

  const editingId = document.getElementById("editCourseId").value.trim();
  const payload = {
    code: document.getElementById("editCourseCode").value.trim(),
    category: document.getElementById("editCourseCategory").value,
    title: document.getElementById("editCourseTitle").value.trim(),
    format: document.getElementById("editCourseFormat").value,
    date: document.getElementById("editCourseDate").value.trim(),
    time: document.getElementById("editCourseTime").value.trim(),
    location: document.getElementById("editCourseLocation").value.trim(),
    durationHours: Number(document.getElementById("editCourseHours").value),
    seatsTotal: Number(document.getElementById("editCourseSeats").value),
    trainer: document.getElementById("editCourseTrainer").value.trim(),
    prerequisite: document.getElementById("editCoursePrereq").value.trim(),
    summary: document.getElementById("editCourseSummary").value.trim(),
    objectives: document.getElementById("editCourseObjectives").value
  };

  els.saveCourseBtn.disabled = true;
  try {
    if (editingId) {
      await apiFetch(`/api/courses/${encodeURIComponent(editingId)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      showToast("Maklumat kursus telah dikemas kini.");
    } else {
      await apiFetch("/api/courses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      showToast("Kursus baharu berjaya ditambah.");
    }
    els.courseEditorDialog.close();
    await refreshBootstrap();
  } catch (err) {
    els.courseEditorError.textContent = err.message;
    els.courseEditorError.hidden = false;
  } finally {
    els.saveCourseBtn.disabled = false;
  }
}

async function handleDeleteCourse(courseId) {
  const course = state.courses.find((c) => c.id === courseId);
  if (!course) return;
  const confirmed = window.confirm(
    `Padam kursus "${course.code} — ${course.title}" beserta semua nota dan rekod pendaftarannya?`
  );
  if (!confirmed) return;

  try {
    await apiFetch(`/api/courses/${encodeURIComponent(courseId)}`, { method: "DELETE" });
    await refreshBootstrap();
    showToast(`Kursus ${course.code} telah dipadam.`);
  } catch (err) {
    showToast(err.message);
  }
}

async function handleUploadFile(event) {
  event.preventDefault();
  els.uploadFileError.hidden = true;

  const courseId = state.activeMaterialsCourseId;
  const title = document.getElementById("matFileTitle").value.trim();
  const fileInput = document.getElementById("matFileInput");
  const description = document.getElementById("matFileDesc").value.trim();

  if (!fileInput.files || fileInput.files.length === 0) {
    els.uploadFileError.textContent = "Sila pilih fail nota untuk dimuat naik.";
    els.uploadFileError.hidden = false;
    return;
  }

  const formData = new FormData();
  formData.append("title", title || fileInput.files[0].name);
  formData.append("description", description);
  formData.append("file", fileInput.files[0]);

  els.uploadFileSubmitBtn.disabled = true;
  els.uploadFileSubmitBtn.textContent = "Sedang memuat naik...";
  try {
    await apiFetch(`/api/courses/${encodeURIComponent(courseId)}/materials`, {
      method: "POST",
      body: formData
    });
    els.uploadFileForm.reset();
    await refreshBootstrap();
    showToast("Fail nota berjaya dimuat naik.");
  } catch (err) {
    els.uploadFileError.textContent = err.message;
    els.uploadFileError.hidden = false;
  } finally {
    els.uploadFileSubmitBtn.disabled = false;
    els.uploadFileSubmitBtn.textContent = "Muat Naik Nota";
  }
}

async function handleAddLink(event) {
  event.preventDefault();
  els.addLinkError.hidden = true;

  const courseId = state.activeMaterialsCourseId;
  const title = document.getElementById("matLinkTitle").value.trim();
  const url = document.getElementById("matLinkUrl").value.trim();
  const description = document.getElementById("matLinkDesc").value.trim();

  els.addLinkSubmitBtn.disabled = true;
  try {
    await apiFetch(`/api/courses/${encodeURIComponent(courseId)}/materials`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ type: "link", title, url, description })
    });
    els.addLinkForm.reset();
    await refreshBootstrap();
    showToast("Pautan bahan berjaya ditambah.");
  } catch (err) {
    els.addLinkError.textContent = err.message;
    els.addLinkError.hidden = false;
  } finally {
    els.addLinkSubmitBtn.disabled = false;
  }
}

async function handleDeleteMaterial(courseId, materialId) {
  try {
    await apiFetch(
      `/api/courses/${encodeURIComponent(courseId)}/materials/${encodeURIComponent(materialId)}`,
      { method: "DELETE" }
    );
    await refreshBootstrap();
    showToast("Bahan kursus telah dipadam.");
  } catch (err) {
    showToast(err.message);
  }
}

/* ==========================================================================
   Admin: Generate Course from Notes
   ========================================================================== */
function openGenerateCourseModal() {
  els.genCourseError.hidden = true;
  els.generateCourseForm.reset();
  const statusNote = document.getElementById("genAiStatusNote");
  const modelSelect = document.getElementById("genAiModel");
  if (modelSelect && state.aiGateway && state.aiGateway.defaultModel) {
    modelSelect.value = state.aiGateway.defaultModel;
  }
  if (statusNote) {
    if (state.aiGateway && state.aiGateway.enabled) {
      statusNote.innerHTML = `<strong>AI VPS SG Aktif:</strong> Kursus, infografik modul &amp; bank soalan kuiz akan dijana menggunakan model <code>${escapeHtml(state.aiGateway.defaultModel)}</code>.`;
    } else {
      statusNote.innerHTML = `<strong>Mod Penjana Tempatan:</strong> AI Gateway VPS belum dikonfigurasi (tetapkan <code>AI_GATEWAY_URL</code> &amp; <code>AI_GATEWAY_TOKEN</code> untuk aktifkan Qwen3 27B).`;
    }
  }
  els.generateCourseDialog.showModal();
}

async function handleGenerateCourseSubmit(event) {
  event.preventDefault();
  els.genCourseError.hidden = true;

  const title = document.getElementById("genTitle").value.trim();
  const category = document.getElementById("genCategory").value;
  const passScore = document.getElementById("genPassScore").value;
  const questionCount = document.getElementById("genQuestionCount").value;
  const aiModel = document.getElementById("genAiModel") ? document.getElementById("genAiModel").value : "qwen3.6-27b";
  const includeGraphics = document.getElementById("genIncludeGraphics")
    ? document.getElementById("genIncludeGraphics").checked
    : true;
  const includeWebImages = document.getElementById("genIncludeWebImages")
    ? document.getElementById("genIncludeWebImages").checked
    : true;
  const noteFileInput = document.getElementById("genNoteFile");
  const notesText = document.getElementById("genNotesText").value.trim();

  const hasFile = noteFileInput.files && noteFileInput.files.length > 0;
  if (!hasFile && notesText.length < 60) {
    els.genCourseError.textContent =
      "Sila muat naik fail nota (.pdf, .docx, .txt, .md) atau tampal sekurang-kurangnya beberapa ayat nota.";
    els.genCourseError.hidden = false;
    return;
  }

  const formData = new FormData();
  formData.append("title", title);
  formData.append("category", category);
  formData.append("passScore", passScore);
  formData.append("questionCount", questionCount);
  formData.append("useAi", state.aiGateway && state.aiGateway.enabled ? "true" : "false");
  formData.append("aiModel", aiModel);
  formData.append("includeGraphics", includeGraphics ? "true" : "false");
  formData.append("includeWebImages", includeWebImages ? "true" : "false");
  formData.append("notesText", notesText);
  if (hasFile) {
    formData.append("noteFile", noteFileInput.files[0]);
  }

  els.submitGenCourseBtn.disabled = true;
  els.submitGenCourseBtn.textContent =
    state.aiGateway && state.aiGateway.enabled
      ? "AI VPS SG sedang menjana modul, grafik & kuiz..."
      : "Sedang menjana modul & kuiz...";
  try {
    const res = await apiFetch("/api/admin/generate-course", {
      method: "POST",
      body: formData
    });
    els.generateCourseDialog.close();
    await refreshBootstrap();
    const bankLabel =
      res.course.quizBankCount && res.course.quizBankCount > res.course.quizCount
        ? ` & bank ${res.course.quizBankCount} soalan kuiz`
        : ` & ${res.course.quizCount} soalan kuiz`;
    const aiTag =
      res.course.generationMode && res.course.generationMode.startsWith("ai:")
        ? ` [AI ${res.course.generationMode.slice(3)}]`
        : "";
    showToast(
      `Kursus ${res.course.code}${aiTag} berjaya dijana (${res.course.moduleCount} modul bacaan${bankLabel}).`
    );
  } catch (err) {
    els.genCourseError.textContent = err.message;
    els.genCourseError.hidden = false;
  } finally {
    els.submitGenCourseBtn.disabled = false;
    els.submitGenCourseBtn.textContent = "Jana Kursus & Kuiz Automatik";
  }
}

/* ==========================================================================
   Interactive Course Reader, Progress Track, Randomized Quiz & Certificate
   ========================================================================== */
function stopReadTimer() {
  if (state.learning.timerIntervalId) {
    clearInterval(state.learning.timerIntervalId);
    state.learning.timerIntervalId = null;
  }
  state.learning.timerModuleId = null;
  state.learning.timerRemaining = 0;
}

function formatCountdown(seconds) {
  const s = Math.max(0, Math.floor(seconds));
  const mins = String(Math.floor(s / 60)).padStart(2, "0");
  const secs = String(s % 60).padStart(2, "0");
  return `${mins}:${secs}`;
}

function updateTimerDom() {
  const notice = document.getElementById("readingTimerNotice");
  const countEl = document.getElementById("readingTimerCountdown");
  const completeBtn = document.getElementById("completeModuleBtn");
  if (!notice || !completeBtn) return;

  if (state.learning.timerRemaining > 0) {
    notice.hidden = false;
    completeBtn.hidden = true;
    if (countEl) countEl.textContent = formatCountdown(state.learning.timerRemaining);
  } else {
    notice.hidden = true;
    completeBtn.hidden = false;
  }
}

function startModuleCountdown(courseId, moduleId) {
  if (state.learning.timerModuleId === moduleId && state.learning.timerIntervalId) {
    return;
  }
  stopReadTimer();
  const minSec = Number(state.learning.minReadSeconds ?? 60);
  state.learning.timerModuleId = moduleId;
  state.learning.timerRemaining = minSec;

  if (minSec <= 0) {
    updateTimerDom();
    return;
  }

  // Segerakkan masa mula bacaan dengan pelayan
  apiFetch(`/api/courses/${encodeURIComponent(courseId)}/modules/${encodeURIComponent(moduleId)}/start`, {
    method: "POST"
  })
    .then((res) => {
      if (state.learning.timerModuleId === moduleId && typeof res.remainingSeconds === "number") {
        state.learning.timerRemaining = res.remainingSeconds;
        updateTimerDom();
        if (state.learning.timerRemaining <= 0 && state.learning.timerIntervalId) {
          clearInterval(state.learning.timerIntervalId);
          state.learning.timerIntervalId = null;
        }
      }
    })
    .catch(() => {
      // Kekalkan pemasa tempatan jika pelayan sibuk
    });

  state.learning.timerIntervalId = setInterval(() => {
    if (state.learning.timerModuleId !== moduleId) {
      stopReadTimer();
      return;
    }
    state.learning.timerRemaining = Math.max(0, state.learning.timerRemaining - 1);
    updateTimerDom();
    if (state.learning.timerRemaining <= 0 && state.learning.timerIntervalId) {
      clearInterval(state.learning.timerIntervalId);
      state.learning.timerIntervalId = null;
    }
  }, 1000);
}

async function openLearningModal(courseId) {
  if (!state.user) {
    state.pendingLearnCourseId = courseId;
    openLoginModal("staff");
    showToast("Sila log masuk sebagai Kakitangan untuk menjejak kemajuan dan menerima sijil.");
    return;
  }

  try {
    stopReadTimer();
    const data = await apiFetch(`/api/courses/${encodeURIComponent(courseId)}/learn`);
    state.learning = {
      course: data.course,
      modules: data.modules || [],
      progress: data.progress,
      minReadSeconds: Number(data.minReadSeconds ?? 60),
      activeView: "module",
      activeModuleIndex: 0,
      timerModuleId: null,
      timerRemaining: 0,
      timerIntervalId: null,
      quizAttemptId: null,
      quizQuestions: [],
      quizResult: null
    };

    // Terus lompat ke modul pertama yang belum dibaca jika ada
    const completedSet = new Set(data.progress.completedModuleIds || []);
    const firstIncompleteIdx = state.learning.modules.findIndex((m) => !completedSet.has(m.id));
    if (firstIncompleteIdx >= 0) {
      state.learning.activeModuleIndex = firstIncompleteIdx;
    }

    renderLearningModal();
    els.learningDialog.showModal();
  } catch (err) {
    showToast(err.message);
  }
}

function renderLearningModal() {
  const { course, modules, progress, activeView, activeModuleIndex } = state.learning;
  if (!course || !progress) return;

  els.learnCourseCode.textContent = `${course.code} · ${course.category}`;
  els.learnCourseTitle.textContent = course.title;

  const doneCount = (progress.completedModuleIds || []).length;
  els.learnProgressText.textContent = `${doneCount} / ${modules.length} modul selesai (${progress.percent}%)`;
  els.learnProgressTrack.setAttribute("aria-valuenow", String(progress.percent));
  els.learnProgressFill.style.width = `${progress.percent}%`;

  if (progress.passed) {
    els.learnStatusLabel.textContent = "Lulus & Bersijil";
    els.learnStatusLabel.className = "status-badge status-open";
  } else if (progress.canTakeQuiz) {
    els.learnStatusLabel.textContent = "Sedia untuk Kuiz";
    els.learnStatusLabel.className = "status-badge status-registered";
  } else {
    els.learnStatusLabel.textContent = "Sedang Membaca";
    els.learnStatusLabel.className = "status-badge status-limited";
  }

  const completedSet = new Set(progress.completedModuleIds || []);
  const navItems = modules
    .map((m, idx) => {
      const done = completedSet.has(m.id);
      const isActive = activeView === "module" && activeModuleIndex === idx;
      return `
        <li>
          <button
            type="button"
            class="module-nav-btn ${isActive ? "is-active" : ""}"
            data-learn-nav="module"
            data-mod-index="${idx}"
          >
            <span>${idx + 1}. ${escapeHtml(m.title)}</span>
            <span class="mod-check">${done ? "&#10003;" : ""}</span>
          </button>
        </li>
      `;
    })
    .join("");

  const quizLocked = !progress.canTakeQuiz;
  const quizActive = activeView === "quiz" || activeView === "result";
  els.learnModuleNav.innerHTML =
    navItems +
    `
      <li>
        <button
          type="button"
          class="module-nav-btn ${quizActive ? "is-active" : ""}"
          data-learn-nav="quiz"
          ${quizLocked ? "disabled" : ""}
        >
          <span>Kuiz Penilaian (${progress.passScore}% lulus)</span>
          <span class="mod-check">${progress.passed ? "&#10003;" : quizLocked ? "&#128274;" : ""}</span>
        </button>
      </li>
    `;

  if (activeView === "module") {
    renderReadingPane();
  } else if (activeView === "quiz") {
    stopReadTimer();
    renderQuizPane();
  } else if (activeView === "result") {
    stopReadTimer();
    renderQuizResultPane();
  }
}

function renderReadingPane() {
  const { course, modules, progress, activeModuleIndex } = state.learning;
  const mod = modules[activeModuleIndex];
  if (!mod) return;

  const completedSet = new Set(progress.completedModuleIds || []);
  const isDone = completedSet.has(mod.id);
  const isLast = activeModuleIndex === modules.length - 1;

  if (!isDone) {
    startModuleCountdown(course.id, mod.id);
  } else {
    stopReadTimer();
  }

  const keyPointsHtml =
    mod.keyPoints && mod.keyPoints.length > 0
      ? `
        <div class="reading-keypoints">
          <h4>Isi Penting Modul</h4>
          <ul>
            ${mod.keyPoints.map((pt) => `<li>${escapeHtml(pt)}</li>`).join("")}
          </ul>
        </div>
      `
      : "";

  let nextButtonHtml = "";
  if (!isDone) {
    const isWaiting = state.learning.timerRemaining > 0;
    nextButtonHtml = `
      <div class="reading-timer-notice" id="readingTimerNotice" ${isWaiting ? "" : "hidden"}>
        <span aria-hidden="true">&#9201;</span>
        <span>Bacaan wajib: butang seterusnya muncul dalam <span class="reading-timer-count" id="readingTimerCountdown">${formatCountdown(state.learning.timerRemaining)}</span></span>
      </div>
      <button
        type="button"
        class="btn btn-primary"
        id="completeModuleBtn"
        data-learn-action="complete-module"
        data-mod-id="${escapeHtml(mod.id)}"
        ${isWaiting ? "hidden" : ""}
      >
        ${isLast ? "Tanda Selesai &amp; Buka Kuiz" : "Tanda Selesai &amp; Modul Seterusnya"}
      </button>
    `;
  } else if (!isLast) {
    nextButtonHtml = `
      <button type="button" class="btn btn-primary" data-learn-action="next-module">
        Modul Seterusnya &rarr;
      </button>
    `;
  } else if (progress.passed && progress.certificate) {
    nextButtonHtml = `
      <button type="button" class="btn btn-primary" data-learn-action="open-cert" data-cert-id="${escapeHtml(progress.certificate.id)}">
        Lihat &amp; Cetak Sijil &#10003;
      </button>
    `;
  } else {
    nextButtonHtml = `
      <button type="button" class="btn btn-primary" data-learn-action="start-quiz">
        Mula Jawab Kuiz Penilaian
      </button>
    `;
  }

  const visualSvgHtml = mod.graphicSvg
    ? `
      <div class="module-svg-wrap">
        ${mod.graphicSvg}
        ${mod.graphicCaption ? `<p class="module-visual-caption">${escapeHtml(mod.graphicCaption)}</p>` : ""}
      </div>
    `
    : "";

  const refImgHtml =
    mod.referenceImage && mod.referenceImage.url
      ? `
      <figure class="module-ref-figure" id="moduleRefFigure">
        <img
          src="${escapeHtml(mod.referenceImage.url)}"
          alt="${escapeHtml(mod.referenceImage.caption || mod.title)}"
          class="module-ref-img"
          id="moduleRefImg"
          loading="lazy"
        />
        <figcaption>
          <span>${escapeHtml(mod.referenceImage.caption || mod.title)}</span>
          <a href="${escapeHtml(mod.referenceImage.sourceUrl || mod.referenceImage.url)}" target="_blank" rel="noopener noreferrer">
            Sumber: ${escapeHtml(mod.referenceImage.credit || "Wikimedia Commons")}
          </a>
        </figcaption>
      </figure>
    `
      : "";

  const visualBlockHtml =
    visualSvgHtml || refImgHtml
      ? `<div class="module-visual-block">${visualSvgHtml}${refImgHtml}</div>`
      : "";

  els.learnMainPane.innerHTML = `
    <article class="reading-article">
      <h3>${escapeHtml(mod.title)}</h3>
      <p class="reading-meta">
        Modul ${activeModuleIndex + 1} daripada ${modules.length} &middot; Anggaran bacaan ${mod.estMinutes} minit
        ${isDone ? " &middot; <strong>Selesai dibaca</strong>" : ""}
      </p>
      ${visualBlockHtml}
      <div class="reading-content">${escapeHtml(mod.content)}</div>
      ${keyPointsHtml}
      <div class="form-alert" id="learnActionError" role="alert" hidden></div>
      <div class="reading-actions">
        <button
          type="button"
          class="btn btn-secondary"
          data-learn-action="prev-module"
          ${activeModuleIndex === 0 ? "disabled" : ""}
        >
          &larr; Sebelumnya
        </button>
        ${nextButtonHtml}
      </div>
    </article>
  `;

  const refImgEl = document.getElementById("moduleRefImg");
  const refFigEl = document.getElementById("moduleRefFigure");
  if (refImgEl && refFigEl) {
    refImgEl.addEventListener("error", () => {
      refFigEl.hidden = true;
    });
  }
}

async function handleCompleteModule(moduleId) {
  const { course, modules, activeModuleIndex } = state.learning;
  const errEl = document.getElementById("learnActionError");
  const btn = document.getElementById("completeModuleBtn");
  if (errEl) errEl.hidden = true;
  if (btn) {
    btn.disabled = true;
    btn.dataset.origLabel = btn.textContent;
    btn.textContent = "Menyimpan kemajuan...";
  }
  try {
    const res = await apiFetch(`/api/courses/${encodeURIComponent(course.id)}/progress`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ moduleId })
    });
    state.learning.progress = res.progress;
    await refreshBootstrap();

    if (activeModuleIndex < modules.length - 1) {
      state.learning.activeModuleIndex += 1;
      renderLearningModal();
    } else if (res.progress.canTakeQuiz) {
      showToast("Tahniah! Semua modul selesai dibaca. Kuiz penilaian kini dibuka.");
      await startQuizAttempt();
    } else {
      renderLearningModal();
    }
  } catch (err) {
    const msg = err.message || "Gagal merekod kemajuan modul.";
    if (errEl) {
      errEl.textContent = msg;
      errEl.hidden = false;
    }
    showToast(msg);
    if (btn) {
      btn.disabled = false;
      btn.textContent = btn.dataset.origLabel || "Tanda Selesai & Modul Seterusnya";
    }
    if (msg.toLowerCase().includes("log masuk")) {
      stopReadTimer();
      els.learningDialog.close();
      await refreshBootstrap();
      openLoginModal("staff");
    }
  }
}

async function startQuizAttempt() {
  const { course } = state.learning;
  try {
    const res = await apiFetch(`/api/courses/${encodeURIComponent(course.id)}/quiz/start`, {
      method: "POST"
    });
    state.learning.quizAttemptId = res.attemptId;
    state.learning.quizQuestions = res.questions || [];
    state.learning.quizResult = null;
    state.learning.activeView = "quiz";
    renderLearningModal();
  } catch (err) {
    showToast(err.message);
  }
}

function renderQuizPane() {
  const { progress, quizQuestions } = state.learning;
  const letters = ["A", "B", "C", "D"];

  els.learnMainPane.innerHTML = `
    <div class="quiz-intro-banner">
      <strong>Kuiz Penilaian Tamat Kursus</strong> — Markah lulus: <strong>${progress.passScore}%</strong>.
      Susunan soalan dan pilihan jawapan telah dirawak khas untuk cubaan anda. Jika gagal, anda boleh mengulang jawab dengan susunan soalan baharu.
    </div>
    <form id="activeQuizForm">
      ${quizQuestions
        .map(
          (q, idx) => `
          <div class="quiz-question-card">
            <p class="quiz-q-prompt">${idx + 1}. ${escapeHtml(q.prompt)}</p>
            <div class="quiz-options">
              ${q.options
                .map(
                  (opt, optIdx) => `
                  <label class="quiz-option-label">
                    <input type="radio" name="q_${escapeHtml(q.id)}" value="${optIdx}" required />
                    <span><strong>${letters[optIdx] || ""}.</strong> ${escapeHtml(opt)}</span>
                  </label>
                `
                )
                .join("")}
            </div>
          </div>
        `
        )
        .join("")}
      <div class="form-alert" id="quizSubmitError" role="alert" hidden></div>
      <div class="reading-actions">
        <button type="button" class="btn btn-secondary" data-learn-action="back-to-reading">
          &larr; Semak Semula Nota
        </button>
        <button type="submit" class="btn btn-primary" id="submitQuizBtn">
          Hantar Jawapan Kuiz
        </button>
      </div>
    </form>
  `;

  const quizForm = document.getElementById("activeQuizForm");
  quizForm.addEventListener("submit", handleQuizSubmit);
}

async function handleQuizSubmit(event) {
  event.preventDefault();
  const errEl = document.getElementById("quizSubmitError");
  errEl.hidden = true;

  const { course, quizAttemptId, quizQuestions } = state.learning;
  const answers = {};
  for (const q of quizQuestions) {
    const selected = document.querySelector(`input[name="q_${q.id}"]:checked`);
    if (!selected) {
      errEl.textContent = "Sila jawab semua soalan kuiz sebelum menghantar.";
      errEl.hidden = false;
      return;
    }
    answers[q.id] = Number(selected.value);
  }

  const submitBtn = document.getElementById("submitQuizBtn");
  submitBtn.disabled = true;
  submitBtn.textContent = "Menyemak jawapan...";

  try {
    const res = await apiFetch(`/api/courses/${encodeURIComponent(course.id)}/quiz/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ attemptId: quizAttemptId, answers })
    });
    state.learning.quizResult = res;
    state.learning.activeView = "result";

    // Kemas kini status lulus & sijil
    const updatedLearn = await apiFetch(`/api/courses/${encodeURIComponent(course.id)}/learn`);
    state.learning.progress = updatedLearn.progress;
    await refreshBootstrap();
    renderLearningModal();
  } catch (err) {
    errEl.textContent = err.message;
    errEl.hidden = false;
    submitBtn.disabled = false;
    submitBtn.textContent = "Hantar Jawapan Kuiz";
  }
}

function renderQuizResultPane() {
  const res = state.learning.quizResult;
  if (!res) return;

  const bannerClass = res.passed ? "quiz-result-pass" : "quiz-result-fail";
  const bannerTitle = res.passed
    ? `Tahniah! Anda Lulus (${res.scorePercent}%)`
    : `Belum Mencapai Markah Lulus (${res.scorePercent}%)`;
  const bannerBody = res.passed
    ? `Anda menjawab ${res.correctCount} daripada ${res.totalQuestions} soalan dengan tepat (markah lulus: ${res.passScore}%). Sijil penyertaan dalaman anda kini sedia untuk dicetak.`
    : `Anda menjawab ${res.correctCount} daripada ${res.totalQuestions} soalan dengan tepat. Markah lulus minimum ialah ${res.passScore}%. Sila semak nota semula dan ulang jawab kuiz.`;

  const primaryActionHtml =
    res.passed && res.certificate
      ? `<button type="button" class="btn btn-primary" data-learn-action="open-cert" data-cert-id="${escapeHtml(res.certificate.id)}">Lihat &amp; Cetak Sijil Penyertaan</button>`
      : `<button type="button" class="btn btn-primary" data-learn-action="start-quiz">Ulang Jawab Kuiz (Susunan Baharu)</button>`;

  els.learnMainPane.innerHTML = `
    <div class="quiz-result-banner ${bannerClass}">
      <h3>${escapeHtml(bannerTitle)}</h3>
      <p>${escapeHtml(bannerBody)}</p>
    </div>

    <div class="quiz-review-list">
      ${(res.review || [])
        .map(
          (item, idx) => `
          <div class="quiz-review-item ${item.isCorrect ? "is-correct" : "is-wrong"}">
            <strong>Soalan ${idx + 1}: ${item.isCorrect ? "Tepat ✓" : "Kurang Tepat ✗"}</strong>
            <p style="margin: 0.25rem 0 0; color: var(--text-secondary);">${escapeHtml(item.explanation)}</p>
          </div>
        `
        )
        .join("")}
    </div>

    <div class="reading-actions">
      <button type="button" class="btn btn-secondary" data-learn-action="back-to-reading">
        Kembali ke Modul Bacaan
      </button>
      ${primaryActionHtml}
    </div>
  `;
}

async function openCertificateModal(certId) {
  try {
    const res = await apiFetch(`/api/certificates/${encodeURIComponent(certId)}`);
    const cert = res.certificate;
    const dateFormatted = new Date(cert.issuedAt).toLocaleDateString("ms-MY", {
      day: "numeric",
      month: "long",
      year: "numeric"
    });
    const verifyUrl = `${window.location.origin}/?sijil=${encodeURIComponent(cert.id)}`;
    state.activeCertVerifyUrl = verifyUrl;
    const qrSrc = `https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=${encodeURIComponent(verifyUrl)}`;

    els.certificateSheet.innerHTML = `
      <img src="logo-wadahukur.jpg?v=20261213-logo1" alt="Logo WadahUkur" class="cert-logo" />
      <p class="cert-org">WadahUkur Seksyen Penawanan Data &middot; Portal Latihan &amp; Bahan Kursus Dalaman</p>
      <h3 class="cert-title">Sijil Penyertaan Dalaman</h3>
      <p class="cert-label">Dengan ini diperakui bahawa</p>
      <p class="cert-recipient">${escapeHtml(cert.staffName)}</p>
      <p class="cert-label">ID Kakitangan: <strong>${escapeHtml(cert.staffId)}</strong> &middot; ${escapeHtml(cert.staffDept)}</p>
      <p class="cert-label" style="margin-top: 1rem;">telah berjaya menamatkan pembacaan modul dan lulus penilaian kuiz bagi kursus</p>
      <p class="cert-course">${escapeHtml(cert.courseCode)} — ${escapeHtml(cert.courseTitle)}</p>
      <div class="cert-meta-row">
        <div>No. Rujukan Sijil<strong>${escapeHtml(cert.id)}</strong></div>
        <div>Markah Penilaian<strong>${cert.scorePercent}% (Lulus)</strong></div>
        <div>Tarikh Dikeluarkan<strong>${escapeHtml(dateFormatted)}</strong></div>
      </div>
      <div class="cert-verify-row">
        <img
          src="${qrSrc}"
          alt="Kod QR Pengesahan Sijil ${escapeHtml(cert.id)}"
          class="cert-qr-img"
          id="certQrImg"
          style="display:none"
        />
        <div class="cert-verify-text">
          <strong>Pengesahan Ketulenan Sijil</strong>
          <span>Imbas kod QR atau semak ID <code>${escapeHtml(cert.id)}</code> di portal:<br /></span>
          <a href="${escapeHtml(verifyUrl)}">${escapeHtml(verifyUrl)}</a>
        </div>
      </div>
    `;

    const qrImg = document.getElementById("certQrImg");
    if (qrImg) {
      qrImg.addEventListener("load", () => {
        qrImg.style.display = "block";
      });
      qrImg.addEventListener("error", () => {
        qrImg.style.display = "none";
      });
    }

    els.certificateDialog.showModal();
  } catch (err) {
    showToast(err.message);
  }
}

async function handleVerifyCertSubmit(event) {
  event.preventDefault();
  els.verifyCertError.hidden = true;
  const certId = els.verifyCertInput.value.trim().toUpperCase();
  if (!certId) {
    els.verifyCertError.textContent = "Sila masukkan nombor rujukan sijil.";
    els.verifyCertError.hidden = false;
    return;
  }

  els.submitVerifyCertBtn.disabled = true;
  try {
    await apiFetch(`/api/certificates/${encodeURIComponent(certId)}`);
    els.verifyCertDialog.close();
    await openCertificateModal(certId);
  } catch (err) {
    els.verifyCertError.textContent = err.message;
    els.verifyCertError.hidden = false;
  } finally {
    els.submitVerifyCertBtn.disabled = false;
  }
}

/* ==========================================================================
   Admin: Course Modules & Quiz Editor
   ========================================================================== */
function syncEditorDraftFromDom() {
  const modCards = els.editorModulesList.querySelectorAll("[data-mod-idx]");
  state.contentEditor.modules = Array.from(modCards).map((card) => {
    const idx = Number(card.dataset.modIdx);
    const existing = state.contentEditor.modules[idx] || {};
    return {
      id: existing.id || "",
      title: card.querySelector("[data-field='mod-title']").value,
      content: card.querySelector("[data-field='mod-content']").value,
      keyPoints: card.querySelector("[data-field='mod-keypoints']").value
    };
  });

  const qCards = els.editorQuizList.querySelectorAll("[data-q-idx]");
  state.contentEditor.quiz = Array.from(qCards).map((card) => {
    const idx = Number(card.dataset.qIdx);
    const existing = state.contentEditor.quiz[idx] || {};
    const options = Array.from(card.querySelectorAll("[data-field='q-opt']")).map((inp) => inp.value);
    return {
      id: existing.id || "",
      moduleTitle: existing.moduleTitle || "Umum",
      prompt: card.querySelector("[data-field='q-prompt']").value,
      options,
      correctIndex: Number(card.querySelector("[data-field='q-correct']").value) || 0,
      explanation: card.querySelector("[data-field='q-explanation']").value
    };
  });
}

function renderCourseContentEditor() {
  const { modules, quiz } = state.contentEditor;

  if (modules.length === 0) {
    els.editorModulesList.innerHTML = `<div class="materials-empty">Tiada modul bacaan. Klik "+ Tambah Modul" untuk mencipta modul.</div>`;
  } else {
    els.editorModulesList.innerHTML = modules
      .map((m, idx) => {
        const kpText = Array.isArray(m.keyPoints) ? m.keyPoints.join("\n") : m.keyPoints || "";
        return `
          <div class="editor-item" data-mod-idx="${idx}">
            <div class="editor-item-head">
              <strong>Modul ${idx + 1}</strong>
              <button type="button" class="btn btn-danger-ghost" data-editor-remove="module" data-idx="${idx}">Buang</button>
            </div>
            <div class="form-field">
              <label>Tajuk Modul</label>
              <input type="text" data-field="mod-title" value="${escapeHtml(m.title)}" required />
            </div>
            <div class="form-field">
              <label>Kandungan Nota Modul</label>
              <textarea rows="4" data-field="mod-content" required>${escapeHtml(m.content)}</textarea>
            </div>
            <div class="form-field" style="margin-bottom:0;">
              <label>Isi Penting (satu baris bagi setiap poin)</label>
              <textarea rows="2" data-field="mod-keypoints">${escapeHtml(kpText)}</textarea>
            </div>
          </div>
        `;
      })
      .join("");
  }

  if (quiz.length === 0) {
    els.editorQuizList.innerHTML = `<div class="materials-empty">Tiada soalan kuiz. Klik "+ Tambah Soalan" untuk menambah soalan.</div>`;
  } else {
    const letters = ["A", "B", "C", "D"];
    els.editorQuizList.innerHTML = quiz
      .map((q, idx) => {
        const opts = (q.options || []).slice(0, 4);
        while (opts.length < 4) opts.push("");
        const correctIdx = Number(q.correctIndex ?? 0);
        return `
          <div class="editor-item" data-q-idx="${idx}">
            <div class="editor-item-head">
              <strong>Soalan ${idx + 1}</strong>
              <button type="button" class="btn btn-danger-ghost" data-editor-remove="quiz" data-idx="${idx}">Buang</button>
            </div>
            <div class="form-field">
              <label>Teks Soalan</label>
              <textarea rows="2" data-field="q-prompt" required>${escapeHtml(q.prompt)}</textarea>
            </div>
            <div class="editor-options-grid">
              ${opts
                .map(
                  (optVal, oIdx) => `
                  <div class="form-field" style="margin-bottom:0;">
                    <label>Pilihan ${letters[oIdx]}</label>
                    <input type="text" data-field="q-opt" value="${escapeHtml(optVal)}" />
                  </div>
                `
                )
                .join("")}
            </div>
            <div class="form-row">
              <div class="form-field" style="margin-bottom:0;">
                <label>Jawapan Tepat</label>
                <select data-field="q-correct">
                  ${letters
                    .map(
                      (l, oIdx) =>
                        `<option value="${oIdx}" ${correctIdx === oIdx ? "selected" : ""}>Pilihan ${l}</option>`
                    )
                    .join("")}
                </select>
              </div>
              <div class="form-field" style="margin-bottom:0;">
                <label>Penjelasan Jawapan</label>
                <input type="text" data-field="q-explanation" value="${escapeHtml(q.explanation || "")}" />
              </div>
            </div>
          </div>
        `;
      })
      .join("");
  }
}

async function openCourseContentModal(courseId) {
  els.courseContentError.hidden = true;
  try {
    const res = await apiFetch(`/api/admin/courses/${encodeURIComponent(courseId)}/content`);
    state.contentEditor = {
      courseId,
      modules: res.modules || [],
      quiz: res.quiz || []
    };
    els.contentCourseId.value = courseId;
    els.contentEditorCode.textContent = `${res.course.code} · Editor Kandungan`;
    els.contentEditorTitle.textContent = `Modul & Kuiz: ${res.course.title}`;
    els.contentPassScore.value = res.course.passScore ?? 70;
    els.contentQuizPick.value = res.course.quizPickCount || Math.max(1, (res.quiz || []).length);
    renderCourseContentEditor();
    els.courseContentDialog.showModal();
  } catch (err) {
    showToast(err.message);
  }
}

async function handleSaveCourseContent(event) {
  event.preventDefault();
  els.courseContentError.hidden = true;
  syncEditorDraftFromDom();

  const courseId = els.contentCourseId.value;
  const payload = {
    passScore: Number(els.contentPassScore.value),
    quizPickCount: Number(els.contentQuizPick.value),
    modules: state.contentEditor.modules,
    quiz: state.contentEditor.quiz
  };

  els.saveCourseContentBtn.disabled = true;
  els.saveCourseContentBtn.textContent = "Menyimpan...";
  try {
    const res = await apiFetch(`/api/admin/courses/${encodeURIComponent(courseId)}/content`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    els.courseContentDialog.close();
    await refreshBootstrap();
    showToast(`Modul (${res.moduleCount}) & bank kuiz (${res.quizBankCount} soalan) berjaya disimpan.`);
  } catch (err) {
    els.courseContentError.textContent = err.message;
    els.courseContentError.hidden = false;
  } finally {
    els.saveCourseContentBtn.disabled = false;
    els.saveCourseContentBtn.textContent = "Simpan Modul & Kuiz";
  }
}

/* ==========================================================================
   Event Wiring & Initialization
   ========================================================================== */
function resetFilters() {
  state.search = "";
  state.category = "semua";
  state.format = "semua";
  els.courseSearch.value = "";
  els.formatFilter.value = "semua";
  els.categoryTabs.querySelectorAll(".tab-btn").forEach((btn) => {
    const active = btn.dataset.category === "semua";
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-selected", String(active));
  });
  renderCatalog();
}

function bindBackdropClose(dialog) {
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
}

function toggleAdminView() {
  if (!state.user || state.user.role !== "admin") return;
  state.adminViewActive = !state.adminViewActive;
  renderAll();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function initEvents() {
  // Search & Filters
  els.courseSearch.addEventListener("input", (e) => {
    state.search = e.target.value;
    renderCatalog();
  });
  els.formatFilter.addEventListener("change", (e) => {
    state.format = e.target.value;
    renderCatalog();
  });
  els.categoryTabs.addEventListener("click", (e) => {
    const btn = e.target.closest(".tab-btn");
    if (!btn) return;
    state.category = btn.dataset.category;
    els.categoryTabs.querySelectorAll(".tab-btn").forEach((tab) => {
      const active = tab === btn;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    renderCatalog();
  });
  els.resetFiltersBtn.addEventListener("click", resetFilters);
  els.emptyResetBtn.addEventListener("click", resetFilters);

  // Header & Auth Controls
  els.openLoginBtn.addEventListener("click", () => openLoginModal("staff"));
  els.mobileLoginBtn.addEventListener("click", () => {
    els.mobileNav.hidden = true;
    els.mobileMenuBtn.setAttribute("aria-expanded", "false");
    openLoginModal("staff");
  });
  els.heroAdminLoginLink.addEventListener("click", () => {
    if (state.user && state.user.role === "admin") {
      state.adminViewActive = true;
      renderAll();
    } else {
      openLoginModal("admin");
    }
  });
  els.toggleAdminViewBtn.addEventListener("click", toggleAdminView);
  els.mobileToggleAdminBtn.addEventListener("click", () => {
    els.mobileNav.hidden = true;
    els.mobileMenuBtn.setAttribute("aria-expanded", "false");
    toggleAdminView();
  });
  els.logoutBtn.addEventListener("click", handleLogout);
  els.mobileLogoutBtn.addEventListener("click", () => {
    els.mobileNav.hidden = true;
    els.mobileMenuBtn.setAttribute("aria-expanded", "false");
    handleLogout();
  });

  // Login Dialog
  document.querySelectorAll("[data-login-role]").forEach((btn) => {
    btn.addEventListener("click", () => switchLoginRoleTab(btn.dataset.loginRole));
  });
  els.staffLoginForm.addEventListener("submit", handleStaffLogin);
  els.adminLoginForm.addEventListener("submit", handleAdminLogin);
  els.closeLoginDialog.addEventListener("click", () => els.loginDialog.close());
  els.cancelStaffLogin.addEventListener("click", () => els.loginDialog.close());
  els.cancelAdminLogin.addEventListener("click", () => els.loginDialog.close());
  bindBackdropClose(els.loginDialog);

  // Staff Course Actions
  const handleCardAction = (e) => {
    const btn = e.target.closest("button[data-action]");
    if (!btn) return;
    const { action, courseId, certId } = btn.dataset;
    if (action === "details") openDetailsModal(courseId);
    if (action === "register") openRegistrationModal(courseId);
    if (action === "learn") openLearningModal(courseId);
    if (action === "view-cert" && certId) openCertificateModal(certId);
    if (action === "open-my-regs") {
      renderMyRegistrations();
      els.registrationsDialog.showModal();
    }
  };
  els.upcomingList.addEventListener("click", handleCardAction);
  els.courseGrid.addEventListener("click", handleCardAction);
  els.myLearningBody.addEventListener("click", (e) => {
    const loginBtn = e.target.closest("button[data-mylearn-action='login']");
    if (loginBtn) {
      openLoginModal("staff");
      return;
    }
    handleCardAction(e);
  });

  // Details Dialog
  els.closeDetailsDialog.addEventListener("click", () => els.detailsDialog.close());
  els.closeDetailsFooterBtn.addEventListener("click", () => els.detailsDialog.close());
  els.detailsRegisterBtn.addEventListener("click", () => {
    const cid = els.detailsRegisterBtn.dataset.courseId;
    els.detailsDialog.close();
    openRegistrationModal(cid);
  });
  bindBackdropClose(els.detailsDialog);

  // Registration Dialog
  els.registrationForm.addEventListener("submit", handleRegistrationSubmit);
  els.closeRegDialog.addEventListener("click", () => els.registrationDialog.close());
  els.cancelRegBtn.addEventListener("click", () => els.registrationDialog.close());
  els.doneRegSuccess.addEventListener("click", () => els.registrationDialog.close());
  els.viewMyRegsAfterSuccess.addEventListener("click", () => {
    els.registrationDialog.close();
    renderMyRegistrations();
    els.registrationsDialog.showModal();
  });
  bindBackdropClose(els.registrationDialog);

  // My Registrations Dialog
  const openMyRegs = () => {
    renderMyRegistrations();
    els.registrationsDialog.showModal();
  };
  els.openRegistrationsBtn.addEventListener("click", openMyRegs);
  els.footerOpenRegistrationsBtn.addEventListener("click", openMyRegs);
  els.mobileRegistrationsBtn.addEventListener("click", () => {
    els.mobileNav.hidden = true;
    els.mobileMenuBtn.setAttribute("aria-expanded", "false");
    openMyRegs();
  });
  els.closeMyRegsDialog.addEventListener("click", () => els.registrationsDialog.close());
  els.doneMyRegsBtn.addEventListener("click", () => els.registrationsDialog.close());
  els.myRegsList.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-action='cancel-reg']");
    if (btn) handleCancelRegistration(btn.dataset.regId);
  });
  bindBackdropClose(els.registrationsDialog);

  // Admin Tabs & Actions
  document.querySelectorAll("[data-admin-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchAdminTab(btn.dataset.adminTab));
  });
  els.adminGenerateCourseBtn.addEventListener("click", openGenerateCourseModal);
  els.adminNewCourseBtn.addEventListener("click", () => openCourseEditorModal(null));
  if (els.adminNewStaffBtn) {
    els.adminNewStaffBtn.addEventListener("click", () => openStaffEditorModal(null));
  }
  if (els.adminBulkStaffBtn) {
    els.adminBulkStaffBtn.addEventListener("click", openStaffBulkModal);
  }
  if (els.staffEditorForm) {
    els.staffEditorForm.addEventListener("submit", handleSaveStaff);
    els.closeStaffEditor.addEventListener("click", () => els.staffEditorDialog.close());
    els.cancelStaffEditor.addEventListener("click", () => els.staffEditorDialog.close());
    bindBackdropClose(els.staffEditorDialog);
  }
  if (els.staffBulkForm) {
    els.staffBulkForm.addEventListener("submit", handleBulkStaffImport);
    els.closeStaffBulk.addEventListener("click", () => els.staffBulkDialog.close());
    els.cancelStaffBulk.addEventListener("click", () => els.staffBulkDialog.close());
    bindBackdropClose(els.staffBulkDialog);
  }
  if (els.adminStaffTbody) {
    els.adminStaffTbody.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-admin-staff-action]");
      if (!btn) return;
      const action = btn.dataset.adminStaffAction;
      const recId = btn.dataset.staffRecId;
      if (action === "reset-password") {
        handleResetStaffPassword(recId);
      } else if (action === "edit") {
        const rec = state.adminStaffList.find((s) => s.id === recId);
        if (rec) openStaffEditorModal(rec);
      } else if (action === "toggle-active") {
        handleToggleStaffActive(recId);
      } else if (action === "delete") {
        handleDeleteStaff(recId);
      }
    });
  }
  if (els.staffCredentialsDialog) {
    els.closeStaffCredentials.addEventListener("click", () => els.staffCredentialsDialog.close());
    els.doneStaffCredentialsBtn.addEventListener("click", () => els.staffCredentialsDialog.close());
    els.copyStaffCredentialsBtn.addEventListener("click", async () => {
      const text = state.lastGeneratedCredentials
        .map((r) => `${r.name} | ID: ${r.staffId} | Kata Laluan Sementara: ${r.tempPassword}`)
        .join("\n");
      if (!text) return;
      try {
        await navigator.clipboard.writeText(text);
        showToast("Semua kredensial sementara telah disalin ke papan klip.");
      } catch {
        showToast("Sila salin kredensial daripada jadual.");
      }
    });
    bindBackdropClose(els.staffCredentialsDialog);
  }
  if (els.changePasswordDialog) {
    els.changePasswordForm.addEventListener("submit", handleChangePasswordSubmit);
    els.cpLogoutBtn.addEventListener("click", async () => {
      els.changePasswordDialog.close();
      await handleLogout();
    });
    els.changePasswordDialog.addEventListener("cancel", (e) => {
      if (state.user && state.user.role === "staff" && state.user.mustChangePassword) {
        e.preventDefault();
      }
    });
  }

  // Generate Course from Notes Dialog
  els.generateCourseForm.addEventListener("submit", handleGenerateCourseSubmit);
  els.closeGenCourseDialog.addEventListener("click", () => els.generateCourseDialog.close());
  els.cancelGenCourse.addEventListener("click", () => els.generateCourseDialog.close());
  bindBackdropClose(els.generateCourseDialog);

  // Learning & Quiz Dialog
  els.closeLearningDialog.addEventListener("click", () => {
    stopReadTimer();
    els.learningDialog.close();
  });
  els.learningDialog.addEventListener("close", stopReadTimer);
  bindBackdropClose(els.learningDialog);

  els.learnModuleNav.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-learn-nav]");
    if (!btn || btn.disabled) return;
    if (btn.dataset.learnNav === "module") {
      state.learning.activeView = "module";
      state.learning.activeModuleIndex = Number(btn.dataset.modIndex);
      renderLearningModal();
    } else if (btn.dataset.learnNav === "quiz") {
      startQuizAttempt();
    }
  });

  els.learnMainPane.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-learn-action]");
    if (!btn || btn.disabled) return;
    const action = btn.dataset.learnAction;
    if (action === "complete-module") handleCompleteModule(btn.dataset.modId);
    if (action === "next-module") {
      state.learning.activeModuleIndex = Math.min(
        state.learning.modules.length - 1,
        state.learning.activeModuleIndex + 1
      );
      renderLearningModal();
    }
    if (action === "prev-module") {
      state.learning.activeModuleIndex = Math.max(0, state.learning.activeModuleIndex - 1);
      renderLearningModal();
    }
    if (action === "start-quiz") startQuizAttempt();
    if (action === "back-to-reading") {
      state.learning.activeView = "module";
      renderLearningModal();
    }
    if (action === "open-cert" && btn.dataset.certId) {
      els.learningDialog.close();
      openCertificateModal(btn.dataset.certId);
    }
  });

  // Certificate Dialog & Verification
  els.closeCertDialog.addEventListener("click", () => els.certificateDialog.close());
  els.closeCertFooterBtn.addEventListener("click", () => els.certificateDialog.close());
  els.copyCertLinkBtn.addEventListener("click", async () => {
    if (!state.activeCertVerifyUrl) return;
    try {
      await navigator.clipboard.writeText(state.activeCertVerifyUrl);
      showToast("Pautan pengesahan sijil telah disalin.");
    } catch {
      showToast("Salin pautan daripada sijil: " + state.activeCertVerifyUrl);
    }
  });
  els.printCertBtn.addEventListener("click", () => window.print());
  bindBackdropClose(els.certificateDialog);

  const openVerifyModal = () => {
    els.verifyCertError.hidden = true;
    els.verifyCertForm.reset();
    els.verifyCertDialog.showModal();
  };
  els.openVerifyCertBtn.addEventListener("click", openVerifyModal);
  if (els.heroVerifyCertBtn) {
    els.heroVerifyCertBtn.addEventListener("click", openVerifyModal);
  }
  els.closeVerifyCertDialog.addEventListener("click", () => els.verifyCertDialog.close());
  els.cancelVerifyCert.addEventListener("click", () => els.verifyCertDialog.close());
  els.verifyCertForm.addEventListener("submit", handleVerifyCertSubmit);
  bindBackdropClose(els.verifyCertDialog);

  els.adminRegCourseFilter.addEventListener("change", (e) => {
    state.adminRegFilterCourse = e.target.value;
    renderAdminConsole();
  });
  els.adminProgStatusFilter.addEventListener("change", (e) => {
    state.adminProgStatusFilter = e.target.value;
    renderAdminConsole();
  });
  els.adminProgCourseFilter.addEventListener("change", (e) => {
    state.adminProgCourseFilter = e.target.value;
    renderAdminConsole();
  });
  els.adminProgressTbody.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-admin-action='view-cert']");
    if (btn && btn.dataset.certId) {
      openCertificateModal(btn.dataset.certId);
    }
  });

  els.adminCoursesTbody.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-admin-action]");
    if (!btn) return;
    const { adminAction, courseId } = btn.dataset;
    if (adminAction === "materials") openMaterialsManagerModal(courseId);
    if (adminAction === "content-editor") openCourseContentModal(courseId);
    if (adminAction === "edit-course") {
      const course = state.courses.find((c) => c.id === courseId);
      if (course) openCourseEditorModal(course);
    }
    if (adminAction === "delete-course") handleDeleteCourse(courseId);
  });

  // Course Content Editor Dialog
  els.closeContentEditor.addEventListener("click", () => els.courseContentDialog.close());
  els.cancelContentEditor.addEventListener("click", () => els.courseContentDialog.close());
  els.courseContentForm.addEventListener("submit", handleSaveCourseContent);
  els.addEditorModuleBtn.addEventListener("click", () => {
    syncEditorDraftFromDom();
    const num = state.contentEditor.modules.length + 1;
    state.contentEditor.modules.push({
      id: "",
      title: `Modul ${num}: Tajuk Baharu`,
      content: "",
      keyPoints: []
    });
    renderCourseContentEditor();
  });
  els.addEditorQuestionBtn.addEventListener("click", () => {
    syncEditorDraftFromDom();
    state.contentEditor.quiz.push({
      id: "",
      moduleTitle: "Umum",
      prompt: "",
      options: ["", "", "", ""],
      correctIndex: 0,
      explanation: ""
    });
    renderCourseContentEditor();
  });
  const handleRemoveEditorItem = (e) => {
    const btn = e.target.closest("button[data-editor-remove]");
    if (!btn) return;
    syncEditorDraftFromDom();
    const idx = Number(btn.dataset.idx);
    if (btn.dataset.editorRemove === "module") {
      state.contentEditor.modules.splice(idx, 1);
    } else if (btn.dataset.editorRemove === "quiz") {
      state.contentEditor.quiz.splice(idx, 1);
    }
    renderCourseContentEditor();
  };
  els.editorModulesList.addEventListener("click", handleRemoveEditorItem);
  els.editorQuizList.addEventListener("click", handleRemoveEditorItem);
  bindBackdropClose(els.courseContentDialog);

  els.adminRegsTbody.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-action='cancel-reg']");
    if (btn) handleCancelRegistration(btn.dataset.regId);
  });

  // Course Editor Dialog
  els.courseEditorForm.addEventListener("submit", handleSaveCourse);
  els.closeCourseEditor.addEventListener("click", () => els.courseEditorDialog.close());
  els.cancelCourseEditor.addEventListener("click", () => els.courseEditorDialog.close());
  bindBackdropClose(els.courseEditorDialog);

  // Materials Manager Dialog
  document.querySelectorAll("[data-mat-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchMaterialTab(btn.dataset.matTab));
  });
  els.uploadFileForm.addEventListener("submit", handleUploadFile);
  els.addLinkForm.addEventListener("submit", handleAddLink);
  els.closeMaterialsDialog.addEventListener("click", () => els.materialsManagerDialog.close());
  els.adminMaterialsList.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-admin-action='delete-material']");
    if (btn) handleDeleteMaterial(btn.dataset.courseId, btn.dataset.materialId);
  });
  bindBackdropClose(els.materialsManagerDialog);

  // Mobile Menu Toggle
  els.mobileMenuBtn.addEventListener("click", () => {
    const isHidden = els.mobileNav.hidden;
    els.mobileNav.hidden = !isHidden;
    els.mobileMenuBtn.setAttribute("aria-expanded", String(isHidden));
  });
  els.mobileNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      els.mobileNav.hidden = true;
      els.mobileMenuBtn.setAttribute("aria-expanded", "false");
    });
  });

  // Disclaimer & Cookie Consent
  const COOKIE_CONSENT_KEY = "wadahukur_cookie_consent_v1";
  const saveCookieConsent = (choice) => {
    try {
      window.localStorage.setItem(
        COOKIE_CONSENT_KEY,
        JSON.stringify({ choice, savedAt: new Date().toISOString() })
      );
    } catch {
      // Abaikan jika storan tempatan disekat
    }
    els.cookieConsentBanner.hidden = true;
    showToast(
      choice === "all"
        ? "Persetujuan kuki dan penafian portal telah disimpan."
        : "Tetapan kuki wajib sahaja telah disimpan."
    );
  };

  els.acceptEssentialCookiesBtn.addEventListener("click", () => saveCookieConsent("essential"));
  els.acceptAllCookiesBtn.addEventListener("click", () => saveCookieConsent("all"));
  els.reopenCookieBannerBtn.addEventListener("click", () => {
    els.cookieConsentBanner.hidden = false;
  });

  const openDisclaimer = () => els.disclaimerDialog.showModal();
  els.openDisclaimerBtn.addEventListener("click", openDisclaimer);
  els.bannerOpenDisclaimerBtn.addEventListener("click", openDisclaimer);
  els.closeDisclaimerDialog.addEventListener("click", () => els.disclaimerDialog.close());
  els.closeDisclaimerFooterBtn.addEventListener("click", () => els.disclaimerDialog.close());
  els.openCookieFromDisclaimerBtn.addEventListener("click", () => {
    els.disclaimerDialog.close();
    els.cookieConsentBanner.hidden = false;
  });
  bindBackdropClose(els.disclaimerDialog);

  // Language Switcher (BM / EN)
  const langSwitch = document.getElementById("langSwitch");
  if (langSwitch) {
    langSwitch.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-lang]");
      if (!btn) return;
      const nextLang = btn.dataset.lang;
      if (nextLang !== state.lang) {
        applyLanguage(nextLang, true);
        showToast(nextLang === "en" ? "Language switched to English." : "Bahasa ditukar ke Bahasa Melayu.");
      }
    });
  }
}

function initCookieBanner() {
  try {
    const existing = window.localStorage.getItem("wadahukur_cookie_consent_v1");
    if (!existing) {
      els.cookieConsentBanner.hidden = false;
    }
  } catch {
    els.cookieConsentBanner.hidden = false;
  }
}

function isReducedMotion() {
  return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function animateCourseCards() {
  if (isReducedMotion() || typeof window.gsap === "undefined") return;
  const cards = els.courseGrid.querySelectorAll(".course-card");
  if (!cards.length) return;
  window.gsap.fromTo(
    cards,
    { y: 18, opacity: 0 },
    {
      y: 0,
      opacity: 1,
      duration: 0.45,
      stagger: 0.06,
      ease: "power2.out",
      clearProps: "transform"
    }
  );
}

function initAntigravityMotion() {
  // Active link indicator in sidebar nav
  document.querySelectorAll(".sidebar-nav .nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".sidebar-nav .nav-link").forEach((el) => el.classList.remove("is-current"));
      link.classList.add("is-current");
    });
  });

  if (isReducedMotion() || typeof window.gsap === "undefined") return;
  const gsap = window.gsap;
  if (typeof window.ScrollTrigger !== "undefined") {
    gsap.registerPlugin(window.ScrollTrigger);
  }

  gsap.fromTo(
    ".bento-main-card, .bento-side-card",
    { y: 20, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.55, stagger: 0.1, ease: "power2.out", clearProps: "transform" }
  );

  if (typeof window.ScrollTrigger !== "undefined") {
    gsap.fromTo(
      ".process-step",
      { y: 16, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.45,
        stagger: 0.08,
        ease: "power2.out",
        clearProps: "transform",
        scrollTrigger: { trigger: ".process-steps", start: "top 88%", once: true }
      }
    );
  }
}

async function init() {
  initEvents();
  applyLanguage(state.lang, false);
  initCookieBanner();
  initAntigravityMotion();
  try {
    await refreshBootstrap();
    const params = new URLSearchParams(window.location.search);
    const certParam = params.get("sijil");
    if (certParam) {
      openCertificateModal(certParam.trim().toUpperCase());
    }
  } catch (err) {
    els.catalogResultCount.textContent = "Gagal menyambung ke pelayan portal. Pastikan server.py sedang berjalan.";
    showToast(err.message);
  }
}

init();
