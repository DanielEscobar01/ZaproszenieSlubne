const translations = {
  es: {
    title: "Nos casamos · 20 de mayo de 2028",
    description: "Una invitación muy especial para celebrar nuestro matrimonio.",
    home: "Inicio",
    brand: "NUESTRA HISTORIA",
    eyebrow: "UN MOMENTO PARA RECORDAR",
    guestLabel: "UNA INVITACIÓN MUY ESPECIAL",
    guestLabelPersonal: "UNA INVITACIÓN PARA",
    headline: "¡Nos<br>casamos!",
    intro: "Hay momentos que se vuelven aún más bonitos cuando los compartimos con las personas que queremos.",
    message: "Y tú eres parte de esta historia.",
    dateLabel: "RESERVA LA FECHA",
    date: "20 de mayo de 2028",
    locationLabel: "LA CEREMONIA",
    location: "Iglesia de San Adalberto · Poznań",
    mapLink: "Ver en Google Maps ↗",
    details: "Muy pronto compartiremos todos los detalles contigo.",
    photoSection: "Nuestra historia en fotos",
    photoAlt: "Tira de cuatro fotografías en blanco y negro de la pareja.",
    machineSave: "RESERVA",
    machineThe: "LA",
    machineDate: "FECHA",
    machineMonth: "MAYO",
    venueEyebrow: "IGLESIA DE SAN ADALBERTO",
    venueTitle: "Un lugar histórico y especial",
    venueName: "La iglesia de San Adalberto",
    venueDescription: ", llamada Kościół św. Wojciecha en polaco, aparece por primera vez en documentos de 1244: ya existía mucho antes del descubrimiento de América en 1492. El edificio actual comenzó a tomar forma en los años 1400 y fue ampliado en siglos posteriores. ",
    venueEmphasis: "San Adalberto",
    venueConclusion: " es patrono de Polonia. Durante la Segunda Guerra Mundial, la iglesia fue una de las dos de Poznań que permanecieron abiertas a los polacos. En 1945 sufrió graves daños durante los combates y después fue reconstruida.",
    mapTitle: "Mapa de la iglesia de San Adalberto en Poznań",
    footerLeft: "CON MUCHO CARIÑO",
    footerRight: "NOS VEMOS EN 2028",
  },
  pl: {
    title: "Bierzemy ślub · 20 maja 2028",
    description: "Wyjątkowe zaproszenie na świętowanie naszego ślubu.",
    home: "Strona główna",
    brand: "NASZA HISTORIA",
    eyebrow: "CHWILA, KTÓRĄ ZAPAMIĘTAMY",
    guestLabel: "WYJĄTKOWE ZAPROSZENIE",
    guestLabelPersonal: "ZAPRASZAMY",
    headline: "Bierzemy<br>ślub!",
    intro: "Są chwile, które stają się jeszcze piękniejsze, gdy dzielimy je z bliskimi.",
    message: "A Ty jesteś częścią naszej historii.",
    dateLabel: "ZAPISZ DATĘ",
    date: "20 maja 2028",
    locationLabel: "CEREMONIA",
    location: "Kościół św. Wojciecha · Poznań",
    mapLink: "Zobacz w Google Maps ↗",
    details: "Wkrótce podzielimy się z Tobą wszystkimi szczegółami.",
    photoSection: "Nasza historia na zdjęciach",
    photoAlt: "Pasek czterech czarno-białych zdjęć pary z fotobudki.",
    machineSave: "ZAPISZ",
    machineThe: "TĘ",
    machineDate: "DATĘ",
    machineMonth: "MAJA",
    venueEyebrow: "KOŚCIÓŁ ŚW. WOJCIECHA",
    venueTitle: "Dlaczego to miejsce?",
    venueName: "Kościół św. Wojciecha",
    venueDescription: " po hiszpańsku nazywany jest kościołem San Adalberto. Adalberto to imię taty Daniela, który zmarł w 2014 roku. Rodzina jest dla nas bardzo ważna i chcemy, aby wszyscy byli z nami w tym wyjątkowym dniu. Dlatego wybraliśmy ten kościół na naszą ceremonię — jako symboliczny znak, że ",
    venueEmphasis: "Adalberto, tata Daniela",
    venueConclusion: ", również będzie wtedy obecny wśród nas.",
    mapTitle: "Mapa kościoła św. Wojciecha w Poznaniu",
    footerLeft: "Z CAŁEGO SERCA",
    footerRight: "DO ZOBACZENIA W 2028",
  },
};

const params = new URLSearchParams(window.location.search);
const guestName = params.get("invitado")?.trim() || "";
const guestElement = document.querySelector("#guest-name");
const languageButtons = document.querySelectorAll("[data-language]");
const photoStrip = document.querySelector(".photo-strip");
const photos = photoStrip.querySelectorAll("img");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const initialLanguage = params.get("lang") === "pl" ? "pl" : "es";
let currentPhoto = 1;
let machineVisible = false;
let hasPrinted = false;
let cycleTimer;

guestElement.textContent = guestName;
guestElement.hidden = !guestName;

function setLanguage(language) {
  const copy = translations[language];
  document.documentElement.lang = language;
  document.querySelector("#colombia-message").hidden = language !== "es";
  document.title = copy.title;
  document.querySelector('meta[name="description"]').content = copy.description;
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.dataset.i18n;
    if (key === "headline") {
      element.innerHTML = copy.headline;
    } else {
      element.textContent = copy[key === "guestLabel" && guestName ? "guestLabelPersonal" : key];
    }
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((element) => {
    element.setAttribute("aria-label", copy[element.dataset.i18nAria]);
  });
  document.querySelectorAll("[data-i18n-title]").forEach((element) => {
    element.title = copy[element.dataset.i18nTitle];
  });
  languageButtons.forEach((button) => {
    const active = button.dataset.language === language;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });
}

languageButtons.forEach((button) => {
  button.addEventListener("click", () => setLanguage(button.dataset.language));
});

function printPhoto() {
  photoStrip.classList.remove("is-printing");
  void photoStrip.offsetWidth;
  photoStrip.classList.add("is-printing");
}

function selectPhoto(number) {
  currentPhoto = number;
  photos.forEach((photo, index) => {
    photo.src = `assets/fotos/foto-0${number}-${index + 1}.jpg`;
  });
  printPhoto();
}

function scheduleCycle() {
  clearTimeout(cycleTimer);
  if (!machineVisible || document.hidden || reducedMotion.matches) return;
  cycleTimer = setTimeout(() => {
    selectPhoto(currentPhoto % 4 + 1);
    scheduleCycle();
  }, 8000);
}

document.addEventListener("visibilitychange", scheduleCycle);
reducedMotion.addEventListener("change", scheduleCycle);

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    machineVisible = entries.some((entry) => entry.isIntersecting);
    if (machineVisible && !hasPrinted) {
      printPhoto();
      hasPrinted = true;
    }
    scheduleCycle();
  });
  observer.observe(document.querySelector(".photo-machine"));
} else {
  machineVisible = true;
  printPhoto();
  scheduleCycle();
}

setLanguage(initialLanguage);
