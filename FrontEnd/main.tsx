import { useState, useRef, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  Camera,
  Upload,
  Info,
  ArrowUpRight,
  ArrowRight,
  ArrowLeft,
  X,
  Menu,
  Sun,
  Focus,
  Scan,
  ArrowUp,
} from "lucide-react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";
import "@fontsource-variable/outfit/index.css";
import "@fontsource/instrument-serif/latin-400-italic.css";
import uhoLogo from "./logo_uho.png";
import diktiLogo from "./logo_dikti_berdampak.png";
import "./style.css";

gsap.registerPlugin(useGSAP, ScrollTrigger);
const kinds = ["Utuh", "Belah", "Pecah", "Rusak"];
const descriptions = [
  "Biji masih lengkap dengan lekukan khas mete dan kedua ujung terlihat jelas.",
  "Biji terbelah memanjang. Sisi dalamnya terlihat relatif rata.",
  "Hanya sebagian biji yang tersisa, dengan tepi patahan yang tidak beraturan.",
  "Terlihat bercak gelap atau perubahan warna yang mencolok di permukaan biji.",
];
const tips = [
  [
    Scan,
    "Satu biji per foto",
    "Letakkan satu biji atau potongan mete di tengah latar polos yang kontras.",
  ],
  [
    Sun,
    "Gunakan cahaya merata",
    "Dekatkan ke jendela. Hindari kilatan kamera dan bayangan tangan pada biji.",
  ],
  [
    Focus,
    "Pastikan foto tajam",
    "Tampilkan seluruh biji di dalam bingkai. Ketuk layar untuk memfokuskan kamera sebelum memotret.",
  ],
] as const;
const root = document.getElementById("root")!;
const checking = root.dataset.page === "periksa";
type Panel = "info" | "detail";
type Prediction = { label: string; scores: Record<string, number> };
const endpoint =
  (
    import.meta.env.VITE_API_URL ||
    (import.meta.env.DEV ? "http://127.0.0.1:8000" : "")
  ).replace(/\/$/, "") + "/api/predict";
const percent = new Intl.NumberFormat("id-ID", {
  style: "percent",
  maximumFractionDigits: 1,
});

function formatScore(score: number) {
  if (score > 0.999) return ">99,9%";
  if (score < 0.001) return "<0,1%";
  return percent.format(score);
}

function Result({ result }: { result: Prediction }) {
  const rows = Object.entries(result.scores).sort((a, b) => b[1] - a[1]);
  return (
    <div className="result">
      <h2>
        Hasil <em>pemeriksaan</em>
      </h2>
      <h3>
        {result.label} · {formatScore(result.scores[result.label])}
      </h3>
      {rows.map(([name, score]) => (
        <div className="score" key={name}>
          {name}
          <div>
            <div style={{ width: score * 100 + "%" }} />
          </div>
          {formatScore(score)}
        </div>
      ))}
      <p>
        Skor menunjukkan perkiraan model. Cocokkan kembali dengan kondisi fisik
        biji.
      </p>
      <a className="sample" href="/#kondisi">
        Bandingkan kondisi mete <ArrowRight />
      </a>
    </div>
  );
}

function InspectionStatus() {
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const timer = window.setTimeout(() => setSlow(true), 8000);
    return () => window.clearTimeout(timer);
  }, []);
  return (
    <div className="inspection">
      <div className="inspection-mark" aria-hidden="true">
        <img src="/simbol.svg" alt="" width="48" />
      </div>
      <h2>
        Memeriksa <em>mete</em>
      </h2>
      <p>
        {slow
          ? "Masih menunggu respons server. Pemeriksaan pertama bisa memakan waktu lebih lama."
          : "Hasil akan muncul di sini setelah foto selesai diproses."}
      </p>
    </div>
  );
}

function App() {
  const [menu, setMenu] = useState(false);
  const [panel, setPanel] = useState<Panel>("info");
  const [index, setIndex] = useState(0);
  const [photo, setPhoto] = useState("");
  const [error, setError] = useState("");
  const file = useRef<HTMLInputElement>(null),
    camera = useRef<HTMLInputElement>(null),
    dialog = useRef<HTMLDialogElement>(null);
  const request = useRef(0);
  const upload = useRef<File | null>(null);
  const active = useRef<AbortController | null>(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Prediction | null>(null);
  function cancelInspection() {
    request.current++;
    active.current?.abort();
    active.current = null;
    setBusy(false);
  }
  function reset() {
    cancelInspection();
    upload.current = null;
    setResult(null);
    setPhoto("");
    setError("");
  }
  async function inspect() {
    if (!upload.current || active.current) return;
    const controller = new AbortController();
    const id = request.current;
    active.current = controller;
    setBusy(true);
    setError("");
    const body = new FormData();
    body.append("image", upload.current);
    const timer = window.setTimeout(() => controller.abort(), 90000);
    try {
      const response = await fetch(endpoint, {
        method: "POST",
        body,
        signal: controller.signal,
      });
      const data = await response.json();
      if (id !== request.current) return;
      if (!response.ok) {
        setError(
          typeof data.detail === "string"
            ? data.detail
            : "Pemeriksaan gagal. Coba lagi.",
        );
        return;
      }
      if (
        !kinds.some((k) => k.toLowerCase() === data.label) ||
        !kinds.every((k) => Number.isFinite(data.scores[k.toLowerCase()]))
      )
        throw Error();
      setResult(data);
    } catch {
      if (id === request.current)
        setError("Server belum merespons. Periksa koneksi dan coba lagi.");
    } finally {
      clearTimeout(timer);
      if (id === request.current) {
        active.current = null;
        setBusy(false);
      }
    }
  }
  useGSAP(() => {
    if (checking) return;
    const mm = gsap.matchMedia();
    mm.add(
      "(min-width: 900px) and (prefers-reduced-motion: no-preference)",
      () => {
        gsap.from(".guide h2 span", {
          opacity: 0.25,
          stagger: 0.2,
          scrollTrigger: {
            trigger: ".guide",
            start: "top 90%",
            end: "top 55%",
            scrub: true,
          },
        });
        gsap.to(".intro", {
          scrollTrigger: {
            trigger: ".guide",
            start: "top 25%",
            end: "bottom 55%",
            pin: ".intro",
            pinSpacing: false,
          },
        });
      },
    );
    return () => mm.revert();
  });
  useEffect(
    () => () => {
      if (photo) URL.revokeObjectURL(photo);
    },
    [photo],
  );
  function open(p: Panel, i = 0) {
    setMenu(false);
    setIndex(i);
    setPanel(p);
    if (!dialog.current?.open) dialog.current?.showModal();
    dialog.current!.scrollTop = 0;
  }
  async function preview(f?: File) {
    if (!f) return;
    reset();
    const id = request.current;
    function fail(msg: string) {
      setError(msg);
    }
    if (!["image/png", "image/jpeg", "image/webp"].includes(f.type))
      return fail("Pilih gambar JPG, PNG, atau WebP.");
    if (f.size > 10 * 1024 * 1024) return fail("Ukuran foto melebihi 10 MB.");
    const url = URL.createObjectURL(f),
      img = new Image();
    img.src = url;
    try {
      await img.decode();
    } catch {
      URL.revokeObjectURL(url);
      if (id === request.current)
        fail("Gambar tidak dapat dibaca. Coba foto lain.");
      return;
    }
    if (id !== request.current) {
      URL.revokeObjectURL(url);
      return;
    }
    if (
      Math.max(img.naturalWidth, img.naturalHeight) > 6000 ||
      img.naturalWidth * img.naturalHeight > 16000000
    ) {
      URL.revokeObjectURL(url);
      return fail(
        "Gunakan foto maksimal 16 MP dengan sisi terpanjang 6000 piksel.",
      );
    }
    upload.current = f;
    setPhoto(url);
    setError("");
  }
  const choose = () => file.current?.click();
  return (
    <>
      <header id="atas">
        <div className="wrap bar">
          <a href="/">
            <img src="/logo.svg" alt="Tilik Mete" />
          </a>
          <nav className={menu ? "show" : ""} onClick={() => setMenu(false)}>
            <a href="/" aria-current={!checking ? "page" : undefined}>
              Beranda
            </a>
            <a href="/periksa/" aria-current={checking ? "page" : undefined}>
              Periksa mete
            </a>
            <a href="/#panduan">Panduan foto</a>
          </nav>
          <button className="about" onClick={() => open("info")}>
            <Info /> Tentang model
          </button>
          <button
            className="mobile"
            aria-label="Menu"
            aria-expanded={menu}
            onClick={() => setMenu(!menu)}
          >
            {menu ? <X /> : <Menu />}
          </button>
        </div>
      </header>
      <main>
        {!checking ? (
          <>
            <section className="hero">
              <h1 className="max-w-5xl">
                Tilik{" "}
                <em>
                  satu per satu<span>.</span>
                </em>
              </h1>
              <p>
                Periksa kondisi biji mete dari satu foto.
                <br />
                Kenali apakah biji utuh, belah, pecah, atau rusak.
              </p>
              <div className="actions">
                <a className="pill gold" href="/periksa/">
                  Mulai periksa <ArrowRight />
                </a>
                <a className="pill outline" href="#kondisi">
                  Kenali mete
                </a>
              </div>
            </section>
            <section id="kondisi" className="wrap gallery">
              <div className="heading">
                <h2>
                  Kenali kondisi <em>mete</em>
                </h2>
                <a href="#panduan">
                  Panduan foto <ArrowUpRight />
                </a>
              </div>
              <div className="grid-flow-dense">
                {kinds.map((k, i) => (
                  <button
                    key={k}
                    className="card"
                    onClick={() => open("detail", i)}
                  >
                    <div className={"nut n" + i} />
                    <strong>{k}</strong>
                    <ArrowUpRight />
                  </button>
                ))}
              </div>
            </section>
            <section className="wrap guide" id="panduan">
              <div className="intro">
                <h2>
                  <span>Panduan</span> <img src="/simbol.svg" alt="" />{" "}
                  <span>foto</span>
                </h2>
                <a className="pill dark" href="/periksa/">
                  Mulai periksa <ArrowRight />
                </a>
              </div>
              <div>
                {tips.map(([Icon, title, body]) => (
                  <article key={title}>
                    <Icon />
                    <div>
                      <h3>{title}</h3>
                      <p>{body}</p>
                    </div>
                  </article>
                ))}
              </div>
            </section>
          </>
        ) : (
          <section className="wrap workspace">
            <h1>
              Periksa <em>biji mete</em>
            </h1>
            <p>Gunakan satu foto untuk setiap biji atau potongan mete.</p>
            <div className="bench">
              <div
                className="drop"
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault();
                  preview(e.dataTransfer.files[0]);
                }}
              >
                {[file, camera].map((ref, i) => (
                  <input
                    key={i}
                    hidden
                    ref={ref}
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    capture={i ? "environment" : undefined}
                    onChange={(e) => {
                      preview(e.target.files?.[0]);
                      e.target.value = "";
                    }}
                  />
                ))}

                {photo ? (
                  <>
                    <div className="photo-stage" aria-busy={busy}>
                      <div className="photo-frame">
                        <img
                          className="preview"
                          src={photo}
                          alt="Foto pilihan Anda"
                        />
                        {busy && (
                          <div className="scan-vignette" aria-hidden="true">
                            <div className="scan-beam" />
                          </div>
                        )}
                      </div>
                    </div>
                    <button className="remove" onClick={reset} disabled={busy}>
                      <X />
                      Hapus foto
                    </button>
                  </>
                ) : (
                  <>
                    <img className="mark" src="/simbol.svg" alt="" />
                    <h2>Masukkan foto mete</h2>
                    <p>JPG, PNG, atau WebP hingga 10 MB dan 16 MP</p>
                  </>
                )}
                {error && <p role="alert">{error}</p>}
                <div className="actions">
                  {photo && !result && (
                    <button
                      className="pill dark"
                      disabled={busy}
                      onClick={inspect}
                    >
                      {busy ? (
                        <span className="waiting-dots" aria-hidden="true">
                          <i />
                          <i />
                          <i />
                        </span>
                      ) : (
                        <Scan />
                      )}
                      {busy ? "Memeriksa" : "Periksa foto"}
                    </button>
                  )}
                  <button
                    className={photo ? "pill capture" : "pill dark"}
                    onClick={busy ? cancelInspection : choose}
                  >
                    {busy ? <X /> : <Upload />}
                    {busy ? "Batalkan" : photo ? "Ganti foto" : "Pilih foto"}
                  </button>
                  {!photo && (
                    <button
                      className="pill capture"
                      onClick={() => camera.current?.click()}
                    >
                      <Camera />
                      Ambil foto
                    </button>
                  )}
                </div>
                {!photo && <p className="drag">atau seret foto ke sini</p>}
              </div>
              <aside aria-live="polite">
                {busy ? (
                  <InspectionStatus />
                ) : result ? (
                  <Result result={result} />
                ) : (
                  <>
                    <h2>
                      Panduan <em>foto</em>
                    </h2>
                    {tips.map(([Icon, title]) => (
                      <div key={title}>
                        <Icon />
                        {title}
                      </div>
                    ))}
                    <p role="status">
                      Foto dikirim ke server saat Anda memilih Periksa foto.
                      Foto tidak disimpan setelah pemeriksaan.
                    </p>
                    <a className="sample" href="/#kondisi">
                      Lihat contoh kondisi <ArrowRight />
                    </a>
                  </>
                )}
              </aside>
            </div>
          </section>
        )}
      </main>
      <footer>
        <div className="wrap campus">
          <div className="university">
            <img
              src={uhoLogo}
              alt="Lambang Universitas Halu Oleo"
              width="74"
              height="74"
            />
            <div>
              <strong>Universitas Halu Oleo</strong>
              <p>Jurusan Informatika · Fakultas Teknik</p>
            </div>
          </div>
          <img
            className="dikti"
            src={diktiLogo}
            alt="Diktisaintek Berdampak"
            width="1630"
            height="481"
          />
        </div>
        <div className="footer-base">
          <div className="wrap footer-row">
            <a
              className="footer-brand"
              href="/"
              aria-label="Beranda Tilik Mete"
            >
              <img
                src="/logo-invers.svg"
                alt="Tilik Mete"
                width="150"
                height="33"
              />
            </a>
            <div className="footer-links">
              <a href="https://github.com/yusuf601/gini_doang_pcd/blob/main/paper/main.pdf">
                Makalah <ArrowUpRight />
              </a>
              <a href="https://github.com/yusuf601/gini_doang_pcd">
                GitHub <ArrowUpRight />
              </a>
            </div>
            <a className="to-top" href="#atas" aria-label="Kembali ke atas">
              <span>Kembali ke atas</span>
              <ArrowUp />
            </a>
          </div>
        </div>
      </footer>
      <dialog
        ref={dialog}
        aria-label="Tilik Mete"
        onClick={(e) => {
          if (e.target === dialog.current) dialog.current.close();
        }}
      >
        <div className="panel">
          <button
            aria-label="Tutup"
            className="close"
            onClick={() => dialog.current?.close()}
          >
            <X />
          </button>
          {panel === "info" ? (
            <>
              <h2>Tentang model</h2>
              <p>
                Tilik Mete menggunakan ConvNeXt Tiny untuk memperkirakan kondisi
                visual satu biji mete.
              </p>
              <p>
                Dalam pengujian pada 200 foto berlatar hitam, 159 prediksi benar
                (79,5%). Model mengenali 30 dari 50 biji utuh. Hasil bisa
                berbeda pada latar lain.
              </p>
              <p>
                Model hanya mengenali empat kelas dan tidak menilai keamanan
                pangan. Foto selain mete juga bisa mendapat skor tinggi.
              </p>
            </>
          ) : (
            <>
              <h2>Kondisi mete</h2>
              <div className="slide">
                <div className={"nut n" + index} />
                <button
                  aria-label="Sebelumnya"
                  onClick={() => setIndex((index + 3) % 4)}
                >
                  <ArrowLeft />
                </button>
                <button
                  aria-label="Berikutnya"
                  onClick={() => setIndex((index + 1) % 4)}
                >
                  <ArrowRight />
                </button>
              </div>
              <div aria-live="polite">
                <h3>{kinds[index]}</h3>
                <p>{descriptions[index]}</p>
              </div>
              <a className="pill dark" href="/periksa/">
                Mulai periksa <ArrowRight />
              </a>
            </>
          )}
        </div>
      </dialog>
    </>
  );
}
createRoot(root).render(<App />);
