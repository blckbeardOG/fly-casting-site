(function () {
  const storageKey = "castaway-casting-calendar";
  const grid = document.getElementById("calendar-grid");
  const monthLabel = document.getElementById("calendar-month");
  const agendaList = document.getElementById("calendar-agenda-list");
  const dialog = document.getElementById("calendar-admin-dialog");
  const form = document.getElementById("calendar-event-form");
  const idInput = document.getElementById("calendar-event-id");
  const titleInput = document.getElementById("calendar-event-title");
  const dateInput = document.getElementById("calendar-event-date");
  const timeInput = document.getElementById("calendar-event-time");
  const locationInput = document.getElementById("calendar-event-location");
  const detailsInput = document.getElementById("calendar-event-details");
  const saveButton = document.getElementById("calendar-event-save");
  const adminList = document.getElementById("calendar-admin-list");

  if (!grid || !monthLabel || !agendaList || !dialog || !form) return;

  let events = [];
  let visibleMonth = new Date();
  visibleMonth = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth(), 1);

  const toDateKey = (date) => {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  };

  const parseDate = (dateKey) => {
    const parts = String(dateKey).split("-").map(Number);
    return parts.length === 3 ? new Date(parts[0], parts[1] - 1, parts[2]) : null;
  };

  const formatTime = (time) => {
    if (!time) return "";
    const [hour, minute] = time.split(":").map(Number);
    const date = new Date(2000, 0, 1, hour, minute);
    return new Intl.DateTimeFormat(undefined, {
      hour: "numeric",
      minute: minute ? "2-digit" : undefined
    }).format(date);
  };

  const createId = () => {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID();
    }
    return `event-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  };

  const normalizeEvents = (value) => {
    if (!Array.isArray(value)) throw new Error("Calendar JSON must contain an array.");
    return value.filter((event) => (
      event &&
      typeof event.title === "string" &&
      /^\d{4}-\d{2}-\d{2}$/.test(event.date)
    )).map((event) => ({
      id: typeof event.id === "string" ? event.id : createId(),
      title: event.title.trim().slice(0, 80),
      date: event.date,
      time: typeof event.time === "string" ? event.time.slice(0, 5) : "",
      location: typeof event.location === "string" ? event.location.trim().slice(0, 120) : "",
      details: typeof event.details === "string" ? event.details.trim().slice(0, 500) : ""
    })).filter((event) => event.title);
  };

  const saveLocalEvents = () => {
    try {
      localStorage.setItem(storageKey, JSON.stringify(events));
    } catch (error) {
      console.warn("Casting calendar changes could not be saved in this browser.", error);
    }
  };

  const loadEvents = async () => {
    try {
      const saved = localStorage.getItem(storageKey);
      if (saved) {
        try {
          events = normalizeEvents(JSON.parse(saved));
        } catch (error) {
          console.warn("Saved casting calendar data was invalid and will be reset.", error);
          localStorage.removeItem(storageKey);
          const response = await fetch("./data/calendar.json");
          if (!response.ok) throw new Error(`Calendar data request failed: ${response.status}`);
          events = normalizeEvents(await response.json());
        }
      } else {
        const response = await fetch("./data/calendar.json");
        if (!response.ok) throw new Error(`Calendar data request failed: ${response.status}`);
        events = normalizeEvents(await response.json());
      }
    } catch (error) {
      console.error("Unable to load the casting calendar.", error);
      events = [];
    }
    render();
  };

  const eventsOnDate = (date) => events
    .filter((event) => event.date === toDateKey(date))
    .sort((a, b) => (a.time || "").localeCompare(b.time || ""));

  const renderGrid = () => {
    grid.replaceChildren();
    monthLabel.textContent = new Intl.DateTimeFormat(undefined, {
      month: "long",
      year: "numeric"
    }).format(visibleMonth);

    const firstDay = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth(), 1);
    const start = new Date(firstDay);
    start.setDate(firstDay.getDate() - firstDay.getDay());
    const todayKey = toDateKey(new Date());

    for (let index = 0; index < 42; index += 1) {
      const date = new Date(start);
      date.setDate(start.getDate() + index);
      const dateKey = toDateKey(date);
      const dayEvents = eventsOnDate(date);
      const cell = document.createElement("div");
      cell.className = "calendar-day";
      if (date.getMonth() !== visibleMonth.getMonth()) cell.classList.add("is-outside");
      if (dateKey === todayKey) cell.classList.add("is-today");

      const dayNumber = document.createElement("span");
      dayNumber.className = "calendar-day-number";
      dayNumber.textContent = String(date.getDate());
      cell.append(dayNumber);

      dayEvents.forEach((event) => {
        const item = document.createElement("button");
        item.type = "button";
        item.className = "calendar-event";
        item.textContent = event.time ? `${formatTime(event.time)} ${event.title}` : event.title;
        item.addEventListener("click", () => editEvent(event.id));
        cell.append(item);
      });
      grid.append(cell);
    }
  };

  const renderAgenda = () => {
    agendaList.replaceChildren();
    const todayKey = toDateKey(new Date());
    const upcoming = events
      .filter((event) => event.date >= todayKey)
      .sort((a, b) => `${a.date}-${a.time}`.localeCompare(`${b.date}-${b.time}`))
      .slice(0, 8);

    if (upcoming.length === 0) {
      const empty = document.createElement("p");
      empty.className = "calendar-empty";
      empty.textContent = "No casting dates have been added yet.";
      agendaList.append(empty);
      return;
    }

    upcoming.forEach((event) => {
      const date = parseDate(event.date);
      if (!date) return;
      const item = document.createElement("article");
      item.className = "calendar-agenda-item";

      const dateBox = document.createElement("div");
      dateBox.className = "calendar-agenda-date";
      const month = document.createElement("span");
      month.textContent = new Intl.DateTimeFormat(undefined, { month: "short" }).format(date);
      const day = document.createElement("strong");
      day.textContent = String(date.getDate());
      dateBox.append(month, day);

      const copy = document.createElement("div");
      const title = document.createElement("h4");
      title.textContent = event.title;
      copy.append(title);
      if (event.time) {
        const time = document.createElement("p");
        time.textContent = formatTime(event.time);
        copy.append(time);
      }
      if (event.location) {
        const location = document.createElement("p");
        location.textContent = event.location;
        copy.append(location);
      }
      if (event.details) {
        const details = document.createElement("p");
        details.textContent = event.details;
        copy.append(details);
      }
      item.append(dateBox, copy);
      agendaList.append(item);
    });
  };

  const renderAdminList = () => {
    if (!adminList) return;
    adminList.replaceChildren();
    const sorted = [...events].sort((a, b) => `${a.date}-${a.time}`.localeCompare(`${b.date}-${b.time}`));
    if (sorted.length === 0) {
      const empty = document.createElement("p");
      empty.className = "calendar-empty";
      empty.textContent = "No events scheduled.";
      adminList.append(empty);
      return;
    }
    sorted.forEach((event) => {
      const row = document.createElement("article");
      row.className = "calendar-admin-row";
      const copy = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = event.title;
      const meta = document.createElement("span");
      meta.textContent = [event.date, event.time, event.location].filter(Boolean).join(" · ");
      copy.append(title, meta);

      const actions = document.createElement("div");
      const edit = document.createElement("button");
      edit.type = "button";
      edit.textContent = "Edit";
      edit.className = "calendar-text-button";
      edit.addEventListener("click", () => editEvent(event.id));
      const remove = document.createElement("button");
      remove.type = "button";
      remove.textContent = "Delete";
      remove.className = "calendar-text-button is-danger";
      remove.addEventListener("click", () => {
        events = events.filter((candidate) => candidate.id !== event.id);
        saveLocalEvents();
        render();
      });
      actions.append(edit, remove);
      row.append(copy, actions);
      adminList.append(row);
    });
  };

  const render = () => {
    renderGrid();
    renderAgenda();
    renderAdminList();
  };

  const resetForm = () => {
    form.reset();
    idInput.value = "";
    saveButton.textContent = "Add event";
  };

  const closeDialog = () => {
    if (typeof dialog.close === "function") dialog.close();
    else dialog.removeAttribute("open");
  };

  const editEvent = (id) => {
    const event = events.find((candidate) => candidate.id === id);
    if (!event) return;
    idInput.value = event.id;
    titleInput.value = event.title;
    dateInput.value = event.date;
    timeInput.value = event.time;
    locationInput.value = event.location;
    detailsInput.value = event.details;
    saveButton.textContent = "Save changes";
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const nextEvent = {
      id: idInput.value || createId(),
      title: titleInput.value.trim(),
      date: dateInput.value,
      time: timeInput.value,
      location: locationInput.value.trim(),
      details: detailsInput.value.trim()
    };
    if (!nextEvent.title || !nextEvent.date) return;
    const existingIndex = events.findIndex((candidate) => candidate.id === nextEvent.id);
    if (existingIndex >= 0) events[existingIndex] = nextEvent;
    else events.push(nextEvent);
    saveLocalEvents();
    resetForm();
    render();
    closeDialog();
  });

  document.getElementById("calendar-event-reset").addEventListener("click", resetForm);
  document.getElementById("calendar-admin-open").addEventListener("click", () => {
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  });
  document.getElementById("calendar-admin-close").addEventListener("click", () => {
    closeDialog();
  });
  document.getElementById("calendar-prev").addEventListener("click", () => {
    visibleMonth = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth() - 1, 1);
    renderGrid();
  });
  document.getElementById("calendar-next").addEventListener("click", () => {
    visibleMonth = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth() + 1, 1);
    renderGrid();
  });

  document.getElementById("calendar-export").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(events, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "casting-calendar.json";
    link.click();
    URL.revokeObjectURL(url);
  });

  const importFile = document.getElementById("calendar-import-file");
  document.getElementById("calendar-import").addEventListener("click", () => importFile.click());
  importFile.addEventListener("change", async () => {
    const file = importFile.files && importFile.files[0];
    if (!file) return;
    try {
      events = normalizeEvents(JSON.parse(await file.text()));
      saveLocalEvents();
      resetForm();
      render();
    } catch (error) {
      window.alert("Could not import that calendar. Choose a valid casting-calendar JSON file.");
    } finally {
      importFile.value = "";
    }
  });

  loadEvents();
})();
