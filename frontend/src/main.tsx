import { useEffect, useState, type FormEvent } from "react";
import { createRoot } from "react-dom/client";
import { ApiError, api, levels, levelLabels, type Document, type Level, type Resource, type Session } from "./api";
import "./style.css";

type Page = "register" | "login" | "library";
type ReadResult = { resource: Resource; status: number; message: string } | null;

function pageFromUrl(): Page {
  const path = location.pathname.replace(/\/$/, "");
  if (path === "/library" || path === "/archive") return "library";
  return path === "/login" ? "login" : "register";
}

function LevelTag({ level }: { level: Level }) {
  return <span className={`tag ${level}`}><i aria-hidden="true" />{levelLabels[level]}</span>;
}

function App() {
  const [page, setPage] = useState(pageFromUrl);
  const [session, setSession] = useState<Session | null>(null);
  const [candidate, setCandidate] = useState("");
  const [demo, setDemo] = useState(false);
  const [languageOpen, setLanguageOpen] = useState(false);

  useEffect(() => {
    const onPop = () => setPage(pageFromUrl());
    window.addEventListener("popstate", onPop);
    api<{ enabled: boolean }>("/demo").then(({ enabled }) => setDemo(enabled)).catch(() => {});
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  function go(next: Page, login = "") {
    if (location.pathname !== `/${next}`) history.pushState(null, "", `/${next}`);
    setCandidate(login);
    setPage(next);
  }

  return <>
    <header className="top">
      <div className="top-inner">
        <a className="brand" href="/register" onClick={(event) => { event.preventDefault(); go("register"); }}>
          <img src="/assets/logo-steam.svg" width="144.5" height="44" alt="Steam" />
        </a>
        <nav aria-label="Основная навигация">
          <a className="selected" href="https://store.steampowered.com/" target="_blank" rel="noreferrer">МАГАЗИН</a>
          <a href="https://steamcommunity.com/" target="_blank" rel="noreferrer">СООБЩЕСТВО</a>
          <a href="https://store.steampowered.com/about/" target="_blank" rel="noreferrer">ИНФОРМАЦИЯ</a>
          <a href="https://help.steampowered.com/ru/" target="_blank" rel="noreferrer">ПОДДЕРЖКА</a>
        </nav>
        <div className="account-nav">
          <a className="install" href="https://store.steampowered.com/about/" target="_blank" rel="noreferrer">Установить Steam</a>
          <a href="/login" onClick={(event) => { event.preventDefault(); go("login"); }}>вход</a>
          <span aria-hidden="true">|</span>
          <div className="language">
            <button type="button" aria-expanded={languageOpen} onClick={() => setLanguageOpen(!languageOpen)}>язык <span aria-hidden="true">▾</span></button>
            {languageOpen && <div className="language-menu"><button type="button" onClick={() => setLanguageOpen(false)}>Русский ✓</button></div>}
          </div>
        </div>
      </div>
    </header>
    <div className="header-space" />
    <main className="layout">
      {page === "library" && session
        ? <Library key={session.token} session={session} onLogout={() => { setSession(null); go("login"); }} />
        : <section className="gateway">
          <AuthForm
            key={`${page}/${candidate}`}
            register={page === "register"}
            initialLogin={candidate}
            demo={demo}
            onGo={go}
            onLogin={(next) => { setSession(next); go("library"); }}
          />
        </section>}
    </main>
  </>;
}

type AuthProps = {
  register: boolean;
  initialLogin: string;
  demo: boolean;
  onGo: (page: Page, login?: string) => void;
  onLogin: (session: Session) => void;
};

function AuthForm({ register, initialLogin, demo, onGo, onLogin }: AuthProps) {
  const [login, setLogin] = useState(initialLogin);
  const [password, setPassword] = useState("");
  const [visible, setVisible] = useState(false);
  const [error, setError] = useState("");
  const [created, setCreated] = useState(false);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    const options = { method: "POST", body: JSON.stringify({ login, password }) };
    try {
      if (register) {
        await api("/register", options);
        setCreated(true);
        setPassword("");
      } else {
        onLogin(await api<Session>("/login", options));
      }
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const title = register ? "СОЗДАНИЕ АККАУНТА" : "ВХОД";
  return <div className="access-panel">
    <h1>{title}</h1>
    {created ? <div className="completion">
      <div className="result positive" role="status"><strong>Аккаунт создан</strong><span>Уровень допуска: открытый.</span></div>
      <button className="primary" type="button" onClick={() => onGo("login", login)}>Перейти ко входу</button>
    </div> : <form onSubmit={submit}>
      <div className="form-row">
        <label htmlFor="login">Логин</label>
        <input id="login" autoComplete="username" value={login} required maxLength={32} onChange={(event) => setLogin(event.target.value)} />
      </div>
      <div className="form-row">
        <label htmlFor="password">Пароль</label>
        <div className="password">
          <input id="password" autoComplete={register ? "new-password" : "current-password"} value={password} required maxLength={1024} type={visible ? "text" : "password"} aria-describedby={register ? "password-hint" : undefined} onChange={(event) => setPassword(event.target.value)} />
          <button type="button" onClick={() => setVisible(!visible)}>{visible ? "Скрыть" : "Показать"}</button>
        </div>
        {register && <p className="hint" id="password-hint">От 8 символов. Добавьте заглавную и строчную буквы, цифру и спецсимвол.</p>}
      </div>
      {error && <div className="result negative" role="alert">{error}</div>}
      <button className="primary" type="submit" disabled={busy}>{busy ? "Подождите…" : register ? "Создать аккаунт" : "Войти в библиотеку"}</button>
    </form>}
    {!created && <div className="alternate">
      {register ? "Уже есть аккаунт?" : "Нет аккаунта?"}{" "}
      <button type="button" className="text-button" onClick={() => onGo(register ? "login" : "register")}>{register ? "Войти" : "Зарегистрироваться"}</button>
    </div>}
    {!register && demo && <div className="demo">
      <p>Демонстрационные аккаунты</p>
      <div className="demo-buttons">{levels.map((level) =>
        <button key={level} type="button" className="ghost" onClick={() => { setError(""); setLogin(`demo.${level}`); }}>
          {levelLabels[level]}
        </button>
      )}</div>
    </div>}
  </div>;
}

function Library({ session, onLogout }: { session: Session; onLogout: () => void }) {
  const [resources, setResources] = useState<Resource[] | null>(null);
  const [listError, setListError] = useState("");
  const [readResult, setReadResult] = useState<ReadResult>(null);
  const [pendingId, setPendingId] = useState<number | null>(null);
  const [reload, setReload] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    api<Resource[]>("/resources", { signal: controller.signal }, session.token)
      .then(setResources)
      .catch((failure) => { if (!controller.signal.aborted) setListError(failure.message); });
    return () => controller.abort();
  }, [session.token, reload]);

  async function open(resource: Resource) {
    setPendingId(resource.id);
    setReadResult(null);
    try {
      const record = await api<Document>(`/resources/${resource.id}`, {}, session.token);
      setReadResult({ resource, status: 200, message: record.content });
    } catch (failure) {
      setReadResult({ resource, status: failure instanceof ApiError ? failure.status : 0, message: (failure as Error).message });
    } finally {
      setPendingId(null);
    }
  }

  return <section className="library">
    <header className="library-header">
      <div><p className="section-label">STEAM</p><h1>Библиотека</h1></div>
      <div className="identity"><div><strong>{session.login}</strong><LevelTag level={session.clearance} /></div><button className="ghost" onClick={onLogout}>Сменить аккаунт</button></div>
    </header>
    <p className="intro">Сообщество, тестовые ветки и материалы Steamworks. Для открытия нужен допуск не ниже уровня секретности материала.</p>
    {listError && <div className="result negative" role="alert">{listError}{" "}<button className="text-button" onClick={() => { setListError(""); setReload(reload + 1); }}>Повторить</button></div>}
    {resources === null && !listError && <p role="status">Загружаем библиотеку…</p>}
    {resources?.length === 0 && <p>В библиотеке пока нет материалов.</p>}
    <div className="game-grid">{resources?.map((resource) => <article className="game-card" key={resource.id}>
      {resource.classification === "secret"
        ? <div className="game-cover secret-cover" aria-hidden="true"><span>HALF-LIFE <b>3</b></span><small>ЗАКРЫТАЯ СБОРКА</small></div>
        : <img className="game-cover" src={`/assets/library-${resource.classification}.jpg`} alt="" />}
      <div className="game-details">
      <LevelTag level={resource.classification} />
      <h2>{resource.title}</h2>
      <p className={resource.allowed ? "allowed" : "blocked"}>{resource.allowed ? "Доступен" : "Требуется более высокий допуск"}</p>
      <button className="ghost" type="button" disabled={pendingId !== null} onClick={() => open(resource)}>
        {pendingId === resource.id ? "Проверяем…" : resource.allowed ? "Открыть материалы" : "Проверить доступ"} <span aria-hidden="true">↗</span>
      </button>
      </div>
    </article>)}</div>
    {readResult && <div className={`result read-result ${readResult.status === 200 ? "positive" : "negative"}`} role="status">
      <div><strong>{readResult.resource.title}</strong>{readResult.status > 0 && <span className="http-status">HTTP {readResult.status}</span>}</div>
      <p>{readResult.message}</p>
    </div>}
  </section>;
}

createRoot(document.getElementById("root")!).render(<App />);
