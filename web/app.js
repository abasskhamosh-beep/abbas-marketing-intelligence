const translations = {
  fa: {
    brand:"عباس مارکتینگ",workspace:"فضای کاری من",menu:"منوی اصلی",overview:"نمای کلی",projects:"پروژه‌ها",audits:"ممیزی SEO",workflows:"گردش‌کارها",reports:"گزارش‌ها",workspaceSection:"فضای کاری",settings:"تنظیمات",owner:"مدیر فضای کاری",preview:"نسخه نمایشی",overviewLabel:"مرکز کنترل بازاریابی دیجیتال",welcome:"سلام، عباس 👋",welcomeSub:"وضعیت پروژه‌ها و فعالیت‌های بازاریابی خود را یک‌جا بررسی کنید.",newProject:"پروژه جدید",demoNotice:"این رابط در حالت نمایشی است؛ اعداد و پروژه‌های نمونه به API یا داده واقعی متصل نیستند.",activeProjects:"پروژه‌های فعال",auditsDone:"ممیزی‌های انجام‌شده",openIssues:"مسائل نیازمند بررسی",reportsReady:"گزارش‌های آماده",sampleMetric:"داده نمونه",recentProjects:"پروژه‌های اخیر",recentProjectsSub:"نمایی از پروژه‌های ثبت‌شده",viewAll:"مشاهده همه",searchProjects:"جست‌وجوی پروژه...",projectName:"نام پروژه",projectType:"نوع",projectStatus:"وضعیت",lastUpdate:"آخرین به‌روزرسانی",website:"وب‌سایت",academy:"آکادمی زبان",demoStore:"فروشگاه نمونه",ecommerce:"فروشگاهی",active:"فعال",inProgress:"در حال بررسی",paused:"متوقف",noProjects:"پروژه‌ای با این عبارت پیدا نشد.",activity:"فعالیت‌های اخیر",activitySub:"رویدادهای نمونه در فضای کاری",activityOne:"پروژه جدید ثبت شد",activityTwo:"ممیزی SEO ایجاد شد",activityThree:"گزارش آماده شد",today:"امروز",yesterday:"دیروز",threeDays:"۳ روز پیش",workflowTitle:"گردش‌کارهای هوشمند",workflowSub:"قابلیت‌های برنامه‌ریزی‌شده پلتفرم",allWorkflows:"همه گردش‌کارها",seoAuditDesc:"بررسی فنی و ساختاری وب‌سایت",aiSeoDesc:"تحلیل فرصت‌های جست‌وجو با هوش مصنوعی",schemaDesc:"بررسی داده‌های ساختاریافته",planned:"برنامه‌ریزی‌شده",footer:"ساخته‌شده برای تحلیل دقیق‌تر، نه وعده‌های غیرواقعی."
  },
  en: {
    brand:"Abbas Marketing",workspace:"My workspace",menu:"MAIN MENU",overview:"Overview",projects:"Projects",audits:"SEO audits",workflows:"Workflows",reports:"Reports",workspaceSection:"WORKSPACE",settings:"Settings",owner:"Workspace admin",preview:"Demo preview",overviewLabel:"DIGITAL MARKETING CONTROL CENTER",welcome:"Welcome back, Abbas 👋",welcomeSub:"Review your projects and marketing activity in one place.",newProject:"New project",demoNotice:"This is a demo interface. Sample metrics and projects are not connected to a live API or real data.",activeProjects:"Active projects",auditsDone:"Audits completed",openIssues:"Issues to review",reportsReady:"Reports ready",sampleMetric:"Sample data",recentProjects:"Recent projects",recentProjectsSub:"A snapshot of registered projects",viewAll:"View all",searchProjects:"Search projects...",projectName:"Project",projectType:"Type",projectStatus:"Status",lastUpdate:"Last updated",website:"Website",academy:"Language academy",demoStore:"Demo store",ecommerce:"E-commerce",active:"Active",inProgress:"In review",paused:"Paused",noProjects:"No projects match your search.",activity:"Recent activity",activitySub:"Sample workspace events",activityOne:"New project created",activityTwo:"SEO audit created",activityThree:"Report is ready",today:"Today",yesterday:"Yesterday",threeDays:"3 days ago",workflowTitle:"Smart workflows",workflowSub:"Planned platform capabilities",allWorkflows:"All workflows",seoAuditDesc:"Technical and structural website review",aiSeoDesc:"AI-assisted search opportunity analysis",schemaDesc:"Structured data validation",planned:"Planned",footer:"Built for precise analysis, not unrealistic promises."
  }
};

const $ = (selector) => document.querySelector(selector);
let language = "fa";
const toast = (message) => {
  const node = $("#toast");
  node.textContent = message;
  node.classList.add("visible");
  window.setTimeout(() => node.classList.remove("visible"), 2400);
};
function setLanguage(next) {
  language = next;
  const rtl = next === "fa";
  document.documentElement.lang = next;
  document.documentElement.dir = rtl ? "rtl" : "ltr";
  document.title = rtl ? "عباس مارکتینگ | داشبورد" : "Abbas Marketing | Dashboard";
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const value = translations[next][node.dataset.i18n];
    if (value) node.textContent = value;
  });
  document.querySelectorAll("[data-placeholder]").forEach((node) => {
    const value = translations[next][node.dataset.placeholder];
    if (value) node.placeholder = value;
  });
  $("#language-toggle").textContent = rtl ? "EN" : "فا";
  $("#language-toggle").setAttribute("aria-label", rtl ? "Switch to English" : "تغییر زبان به فارسی");
  $("#breadcrumb-current").textContent = translations[next].overview;
}
$("#language-toggle").addEventListener("click", () => setLanguage(language === "fa" ? "en" : "fa"));
document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((item) => {
      item.classList.remove("active");
      item.removeAttribute("aria-current");
    });
    button.classList.add("active");
    button.setAttribute("aria-current", "page");
    $("#breadcrumb-current").textContent = button.querySelector("[data-i18n]").textContent;
    $("#sidebar").classList.remove("open");
    $("#menu-toggle").setAttribute("aria-expanded", "false");
    if (button.dataset.section !== "overview") {
      toast(language === "fa" ? "این بخش در نسخه بعدی به API متصل می‌شود." : "This section will be connected to the API in a later phase.");
    }
  });
});
document.querySelectorAll("[data-go]").forEach((button) => {
  button.addEventListener("click", () => {
    const target = document.querySelector(`.nav-item[data-section="${button.dataset.go}"]`);
    if (target) target.click();
  });
});
$("#project-search").addEventListener("input", (event) => {
  const query = event.target.value.trim().toLocaleLowerCase();
  let visible = 0;
  document.querySelectorAll("#project-rows tr").forEach((row) => {
    const match = row.dataset.search.toLocaleLowerCase().includes(query);
    row.hidden = !match;
    if (match) visible += 1;
  });
  $("#empty-projects").hidden = visible !== 0;
});
$("#dismiss-notice").addEventListener("click", () => $(".notice").remove());
$("#new-project").addEventListener("click", () => {
  toast(language === "fa" ? "فرم ایجاد پروژه پس از اتصال API فعال می‌شود." : "Project creation will be enabled after API integration.");
});
$("#menu-toggle").addEventListener("click", () => {
  const opened = $("#sidebar").classList.toggle("open");
  $("#menu-toggle").setAttribute("aria-expanded", String(opened));
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    $("#sidebar").classList.remove("open");
    $("#menu-toggle").setAttribute("aria-expanded", "false");
  }
});
