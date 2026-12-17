const translations = {
  fa: {
    brand:"عباس مارکتینگ",workspace:"فضای کاری",menu:"منوی اصلی",overview:"نمای کلی",projects:"پروژه‌ها",audits:"ممیزی SEO",workflows:"گردش‌کارها",reports:"گزارش‌ها",workspaceSection:"فضای کاری",settings:"تنظیمات",owner:"حساب کاربری",connected:"حساب متصل",overviewLabel:"مرکز کنترل بازاریابی دیجیتال",welcome:"نمای کلی فضای کاری",welcomeSub:"پروژه‌ها و وضعیت فضای کاری خود را مدیریت کنید.",newProject:"پروژه جدید",demoNotice:"پروژه‌ها از فضای کاری انتخاب‌شده بارگذاری می‌شوند. شاخص‌های SEO پس از اجرای ممیزی واقعی نمایش داده خواهند شد.",activeProjects:"پروژه‌های ثبت‌شده",auditsDone:"ممیزی‌های انجام‌شده",openIssues:"مسائل نیازمند بررسی",reportsReady:"گزارش‌های آماده",liveData:"داده زنده",notAvailable:"هنوز در دسترس نیست",recentProjects:"پروژه‌ها",recentProjectsSub:"اطلاعات واقعی پروژه‌های این فضای کاری",viewAll:"مشاهده همه",searchProjects:"جست‌وجوی پروژه...",projectName:"نام پروژه",projectWebsite:"وب‌سایت",createdAt:"تاریخ ایجاد",noProjects:"هنوز پروژه‌ای در این فضای کاری ثبت نشده است.",loadingProjects:"در حال بارگذاری پروژه‌ها...",activity:"فعالیت‌های اخیر",activitySub:"رویدادهای ثبت‌شده در فضای کاری",activityUnavailable:"هنوز رویدادی برای نمایش ثبت نشده است.",workflowTitle:"گردش‌کارهای هوشمند",workflowSub:"قابلیت‌های برنامه‌ریزی‌شده پلتفرم",allWorkflows:"همه گردش‌کارها",seoAuditDesc:"بررسی فنی و ساختاری وب‌سایت",aiSeoDesc:"تحلیل فرصت‌های جست‌وجو با هوش مصنوعی",schemaDesc:"بررسی داده‌های ساختاریافته",planned:"برنامه‌ریزی‌شده",footer:"ساخته‌شده برای تحلیل دقیق‌تر، نه وعده‌های غیرواقعی.",signInTitle:"ورود به فضای کاری",signInSub:"برای مشاهده پروژه‌ها وارد حساب خود شوید.",emailLabel:"ایمیل",passwordLabel:"رمز عبور",signInButton:"ورود امن",authSecurityNote:"نشست با کوکی امن و محافظت CSRF مدیریت می‌شود.",logout:"خروج",loginFailed:"ورود انجام نشد. ایمیل و رمز عبور را بررسی کنید.",loadFailed:"بارگذاری اطلاعات ناموفق بود. دوباره تلاش کنید.",projectCreateLater:"ثبت پروژه جدید",createProjectTitle:"ثبت پروژه جدید",editProjectTitle:"ویرایش پروژه",projectNameLabel:"نام پروژه",projectWebsiteLabel:"آدرس وب‌سایت",projectActions:"عملیات",editProject:"ویرایش",deleteProject:"حذف",cancel:"انصراف",saveProject:"ذخیره پروژه",savingProject:"در حال ذخیره...",projectSaved:"اطلاعات پروژه ذخیره شد.",projectDeleted:"پروژه حذف شد.",deleteConfirm:"پروژه «{name}» حذف شود؟ این عملیات قابل بازگشت نیست.",projectCreateDenied:"نقش شما اجازه مدیریت پروژه را ندارد.",closeDialog:"بستن پنجره",switchWorkspace:"فضای کاری تغییر کرد."
  },
  en: {
    brand:"Abbas Marketing",workspace:"Workspace",menu:"MAIN MENU",overview:"Overview",projects:"Projects",audits:"SEO audits",workflows:"Workflows",reports:"Reports",workspaceSection:"WORKSPACE",settings:"Settings",owner:"Account",connected:"Connected",overviewLabel:"DIGITAL MARKETING CONTROL CENTER",welcome:"Workspace overview",welcomeSub:"Manage your projects and workspace status in one place.",newProject:"New project",demoNotice:"Projects are loaded from the selected workspace. SEO metrics will appear after real audits are implemented.",activeProjects:"Registered projects",auditsDone:"Audits completed",openIssues:"Issues to review",reportsReady:"Reports ready",liveData:"Live data",notAvailable:"Not available yet",recentProjects:"Projects",recentProjectsSub:"Real project data for this workspace",viewAll:"View all",searchProjects:"Search projects...",projectName:"Project",projectWebsite:"Website",createdAt:"Created",noProjects:"No projects have been added to this workspace yet.",loadingProjects:"Loading projects...",activity:"Recent activity",activitySub:"Events recorded in this workspace",activityUnavailable:"There are no activity events to show yet.",workflowTitle:"Smart workflows",workflowSub:"Planned platform capabilities",allWorkflows:"All workflows",seoAuditDesc:"Technical and structural website review",aiSeoDesc:"AI-assisted search opportunity analysis",schemaDesc:"Structured data validation",planned:"Planned",footer:"Built for precise analysis, not unrealistic promises.",signInTitle:"Sign in to your workspace",signInSub:"Sign in to view your projects.",emailLabel:"Email",passwordLabel:"Password",signInButton:"Sign in securely",authSecurityNote:"Sessions use secure cookies and CSRF protection.",logout:"Sign out",loginFailed:"Sign-in failed. Check your email and password.",loadFailed:"Could not load workspace data. Please try again.",projectCreateLater:"New project",createProjectTitle:"Create a project",editProjectTitle:"Edit project",projectNameLabel:"Project name",projectWebsiteLabel:"Website URL",projectActions:"Actions",editProject:"Edit",deleteProject:"Delete",cancel:"Cancel",saveProject:"Save project",savingProject:"Saving...",projectSaved:"Project saved.",projectDeleted:"Project deleted.",deleteConfirm:"Delete project “{name}”? This action cannot be undone.",projectCreateDenied:"Your role cannot manage projects.",closeDialog:"Close dialog",switchWorkspace:"Workspace changed."
  }
};

const $ = (selector) => document.querySelector(selector);
let language = "fa";
let csrfToken = "";
let currentTenantId = "";
let currentTenantRole = "viewer";
const projectsById = new Map();

function toast(message) {
  const node = $("#toast");
  node.textContent = message;
  node.classList.add("visible");
  window.setTimeout(() => node.classList.remove("visible"), 2600);
}

function setLanguage(next) {
  language = next;
  document.documentElement.lang = next;
  document.documentElement.dir = next === "fa" ? "rtl" : "ltr";
  document.title = next === "fa" ? "عباس مارکتینگ | داشبورد" : "Abbas Marketing | Dashboard";
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const value = translations[next][node.dataset.i18n];
    if (value) node.textContent = value;
  });
  document.querySelectorAll("[data-i18n-aria-label]").forEach((node) => {
    node.setAttribute("aria-label", translations[next][node.dataset.i18nAriaLabel]);
  });
  if ($("#project-dialog").open) {
    const key = $("#project-form").dataset.projectId ? "editProjectTitle" : "createProjectTitle";
    $("#project-dialog-title").textContent = translations[next][key];
  }
  document.querySelectorAll("[data-placeholder]").forEach((node) => {
    const value = translations[next][node.dataset.placeholder];
    if (value) node.placeholder = value;
  });
  $("#language-toggle").textContent = next === "fa" ? "EN" : "فا";
  $("#language-toggle").setAttribute("aria-label", next === "fa" ? "Switch to English" : "تغییر زبان به فارسی");
  $("#breadcrumb-current").textContent = translations[next].overview;
  renderProjectSearch();
}

function readCookie(name) {
  const prefix = name + "=";
  const cookie = document.cookie.split("; ").find((item) => item.startsWith(prefix));
  return cookie ? decodeURIComponent(cookie.slice(prefix.length)) : "";
}

async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (csrfToken && options.method && options.method.toUpperCase() !== "GET") {
    headers.set("X-CSRF-Token", csrfToken);
  }
  if (currentTenantId) headers.set("X-Tenant-ID", currentTenantId);
  const response = await fetch(path, {
    ...options,
    headers,
    credentials: "same-origin"
  });
  if (response.status === 204) return null;
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof payload.detail === "string" ? payload.detail : Array.isArray(payload.detail) ? payload.detail.map((item) => item.msg).join(" ") : "Request failed (" + response.status + ")";
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return payload;
}

async function prepareAnonymousCsrf() {
  const payload = await api("/api/v1/auth/csrf");
  csrfToken = payload.csrf_token;
}

function showLogin(message = "") {
  $("#app-shell").hidden = true;
  $("#auth-panel").hidden = false;
  $("#auth-error").textContent = message;
  $("#auth-error").hidden = !message;
  $("#login-email").focus();
}

function showDashboard(user) {
  $("#auth-panel").hidden = true;
  $("#app-shell").hidden = false;
  $("#account-email").textContent = user.email;
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value || "—");
  return new Intl.DateTimeFormat(language === "fa" ? "fa-IR" : "en-US", { dateStyle: "medium" }).format(date);
}

function renderProjects(projects) {
  const rows = $("#project-rows");
  rows.replaceChildren();
  projectsById.clear();
  const canEdit = ["owner", "admin", "member"].includes(currentTenantRole);
  const canDelete = ["owner", "admin"].includes(currentTenantRole);
  $("#new-project").hidden = !canEdit;
  projects.forEach((project) => {
    projectsById.set(project.id, project);
    const row = document.createElement("tr");
    row.dataset.search = (project.name + " " + project.website_url).toLocaleLowerCase();

    const nameCell = document.createElement("td");
    const mark = document.createElement("span");
    mark.className = "site-favicon";
    mark.textContent = "WWW";
    const name = document.createElement("span");
    name.className = "project-name";
    name.textContent = project.name;
    nameCell.append(mark, name);

    const websiteCell = document.createElement("td");
    websiteCell.className = "website-cell";
    websiteCell.textContent = project.website_url;

    const createdCell = document.createElement("td");
    createdCell.className = "date-cell";
    createdCell.textContent = formatDate(project.created_at);

    const actionsCell = document.createElement("td");
    actionsCell.className = "project-actions";
    if (canEdit) {
      const edit = document.createElement("button");
      edit.type = "button";
      edit.className = "row-action";
      edit.dataset.action = "edit";
      edit.dataset.i18n = "editProject";
      edit.dataset.projectId = project.id;
      edit.textContent = translations[language].editProject;
      actionsCell.append(edit);
    }
    if (canDelete) {
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "row-action danger";
      remove.dataset.action = "delete";
      remove.dataset.i18n = "deleteProject";
      remove.dataset.projectId = project.id;
      remove.textContent = translations[language].deleteProject;
      actionsCell.append(remove);
    }
    if (!canEdit && !canDelete) actionsCell.textContent = "—";
    row.append(nameCell, websiteCell, createdCell, actionsCell);
    rows.append(row);
  });
  $("#project-count").textContent = new Intl.NumberFormat(language === "fa" ? "fa-IR" : "en-US").format(projects.length);
  $("#project-loading").hidden = true;
  renderProjectSearch();
}

function renderProjectSearch() {
  const query = $("#project-search").value.trim().toLocaleLowerCase();
  let visible = 0;
  document.querySelectorAll("#project-rows tr").forEach((row) => {
    const matches = row.dataset.search.includes(query);
    row.hidden = !matches;
    if (matches) visible += 1;
  });
  $("#empty-projects").hidden = visible !== 0 || $("#project-loading").hidden === false;
}

async function loadProjects() {
  $("#project-loading").hidden = false;
  $("#empty-projects").hidden = true;
  const payload = await api("/api/v1/projects");
  renderProjects(payload.projects || []);
}

async function loadWorkspace(user) {
  showDashboard(user);
  const payload = await api("/api/v1/tenants");
  const tenants = payload.tenants || [];
  if (!tenants.length) throw new Error("No workspace membership found.");
  const select = $("#tenant-switch");
  select.replaceChildren();
  tenants.forEach((tenant) => {
    const option = document.createElement("option");
    option.value = tenant.id;
    option.textContent = tenant.name;
    option.dataset.role = tenant.role;
    select.append(option);
  });
  currentTenantId = tenants[0].id;
  currentTenantRole = tenants[0].role;
  select.value = currentTenantId;
  await loadProjects();
}

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("#login-submit");
  $("#auth-error").hidden = true;
  button.disabled = true;
  try {
    const payload = await api("/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: $("#login-email").value.trim(),
        password: $("#login-password").value
      })
    });
    csrfToken = payload.csrf_token;
    await loadWorkspace(payload.user);
  } catch (cause) {
    showLogin(cause.status === 401 ? translations[language].loginFailed : cause.message);
  } finally {
    button.disabled = false;
  }
});

$("#tenant-switch").addEventListener("change", async (event) => {
  currentTenantId = event.target.value;
  currentTenantRole = event.target.selectedOptions[0]?.dataset.role || "viewer";
  try {
    await loadProjects();
    toast(translations[language].switchWorkspace);
  } catch (cause) {
    toast(cause.message || translations[language].loadFailed);
  }
});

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
    if (button.dataset.section !== "overview" && button.dataset.section !== "projects") {
      toast(language === "fa" ? "این قابلیت هنوز به API متصل نشده است." : "This feature is not connected to the API yet.");
    }
  });
});
document.querySelectorAll("[data-go]").forEach((button) => {
  button.addEventListener("click", () => {
    const target = document.querySelector('.nav-item[data-section="' + button.dataset.go + '"]');
    if (target) target.click();
  });
});
$("#project-search").addEventListener("input", renderProjectSearch);
$("#dismiss-notice").addEventListener("click", () => $(".notice").remove());
function openProjectDialog(project = null) {
  if (!["owner", "admin", "member"].includes(currentTenantRole)) {
    toast(translations[language].projectCreateDenied);
    return;
  }
  const dialog = $("#project-dialog");
  const form = $("#project-form");
  form.reset();
  $("#project-form-error").hidden = true;
  $("#project-form-error").textContent = "";
  $("#project-dialog-title").textContent = translations[language][project ? "editProjectTitle" : "createProjectTitle"];
  $("#project-name").value = project?.name || "";
  $("#project-website").value = project?.website_url || "";
  form.dataset.projectId = project?.id || "";
  form.action = project ? "/api/v1/projects/" + encodeURIComponent(project.id) : "/api/v1/projects";
  $("#project-save").textContent = translations[language].saveProject;
  dialog.showModal();
}

$("#new-project").addEventListener("click", () => openProjectDialog());
$("#project-cancel").addEventListener("click", () => $("#project-dialog").close());
$("#project-close").addEventListener("click", () => $("#project-dialog").close());

$("#project-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  const button = $("#project-save");
  const error = $("#project-form-error");
  const projectId = form.dataset.projectId;
  button.disabled = true;
  button.textContent = translations[language].savingProject;
  error.hidden = true;
  try {
    await api(projectId ? "/api/v1/projects/" + encodeURIComponent(projectId) : "/api/v1/projects", {
      method: projectId ? "PATCH" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: $("#project-name").value.trim(),
        website_url: $("#project-website").value.trim()
      })
    });
    $("#project-dialog").close();
    toast(translations[language].projectSaved);
    try { await loadProjects(); } catch { toast(translations[language].loadFailed); }
  } catch (cause) {
    error.textContent = cause.message || translations[language].loadFailed;
    error.hidden = false;
  } finally {
    button.disabled = false;
    button.textContent = translations[language].saveProject;
  }
});

$("#project-rows").addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const project = projectsById.get(button.dataset.projectId);
  if (!project) return;
  if (button.dataset.action === "edit") {
    openProjectDialog(project);
    return;
  }
  if (button.dataset.action !== "delete" || !["owner", "admin"].includes(currentTenantRole)) return;
  const message = translations[language].deleteConfirm.replace("{name}", project.name);
  if (!window.confirm(message)) return;
  button.disabled = true;
  try {
    await api("/api/v1/projects/" + encodeURIComponent(project.id), { method: "DELETE" });
    toast(translations[language].projectDeleted);
    try { await loadProjects(); } catch { toast(translations[language].loadFailed); }
  } catch (cause) {
    toast(cause.message || translations[language].loadFailed);
    button.disabled = false;
  }
});
$("#logout-button").addEventListener("click", async () => {
  try {
    await api("/api/v1/auth/logout", { method: "POST" });
  } finally {
    csrfToken = "";
    currentTenantId = "";
    $("#login-password").value = "";
    showLogin();
    await prepareAnonymousCsrf();
  }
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

async function initialize() {
  try {
    csrfToken = readCookie("ami_csrf");
    if (csrfToken) {
      try {
        const payload = await api("/api/v1/auth/me");
        await loadWorkspace(payload.user);
        return;
      } catch (cause) {
        if (cause.status !== 401) throw cause;
      }
    }
    await prepareAnonymousCsrf();
    showLogin();
  } catch (cause) {
    showLogin(cause.message || translations[language].loadFailed);
  }
}

initialize();
