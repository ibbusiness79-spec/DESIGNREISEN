import { useMemo, useState } from "react";
import api from "../api/client";

const preferenceOptions = [
  "Family-Friendly",
  "Adults Only",
  "Golf",
  "Culinary",
  "Privacy",
  "Spa & Wellness",
  "City Breaks",
  "Round Trips",
  "Cruises",
  "Skiing",
  "Club Holidays",
  "Beach Holidays",
  "Healing",
  "Lifestyle",
  "Nature & Wilderness",
  "Private Villas",
  "Luxury Chalets",
  "Private Flights",
  "Luxury Trains",
];

const continentOptions = ["Africa", "Asia", "Europe", "North America", "South America", "Oceania"];

const countriesByContinent = {
  Africa: [
    "Algeria",
    "Angola",
    "Benin",
    "Botswana",
    "Burkina Faso",
    "Burundi",
    "Cameroon",
    "Cape Verde",
    "Central African Republic",
    "Chad",
    "Comoros",
    "Congo",
    "Djibouti",
    "Egypt",
    "Equatorial Guinea",
    "Eritrea",
    "Eswatini",
    "Ethiopia",
    "Gabon",
    "Gambia",
    "Ghana",
    "Guinea",
    "Guinea-Bissau",
    "Ivory Coast",
    "Kenya",
    "Lesotho",
    "Liberia",
    "Libya",
    "Madagascar",
    "Malawi",
    "Mali",
    "Mauritania",
    "Mauritius",
    "Morocco",
    "Mozambique",
    "Namibia",
    "Niger",
    "Nigeria",
    "Rwanda",
    "Sao Tome and Principe",
    "Senegal",
    "Seychelles",
    "Sierra Leone",
    "Somalia",
    "South Africa",
    "South Sudan",
    "Sudan",
    "Tanzania",
    "Togo",
    "Tunisia",
    "Uganda",
    "Zambia",
    "Zimbabwe",
  ],
  Asia: [
    "Afghanistan",
    "Armenia",
    "Azerbaijan",
    "Bahrain",
    "Bangladesh",
    "Bhutan",
    "Brunei",
    "Cambodia",
    "China",
    "Georgia",
    "India",
    "Indonesia",
    "Iran",
    "Iraq",
    "Israel",
    "Japan",
    "Jordan",
    "Kazakhstan",
    "Kuwait",
    "Kyrgyzstan",
    "Laos",
    "Lebanon",
    "Malaysia",
    "Maldives",
    "Mongolia",
    "Myanmar",
    "Nepal",
    "North Korea",
    "Oman",
    "Pakistan",
    "Philippines",
    "Qatar",
    "Saudi Arabia",
    "Singapore",
    "South Korea",
    "Sri Lanka",
    "Syria",
    "Taiwan",
    "Tajikistan",
    "Thailand",
    "Timor-Leste",
    "Turkey",
    "Turkmenistan",
    "United Arab Emirates",
    "Uzbekistan",
    "Vietnam",
    "Yemen",
  ],
  Europe: [
    "Albania",
    "Andorra",
    "Austria",
    "Belarus",
    "Belgium",
    "Bosnia and Herzegovina",
    "Bulgaria",
    "Croatia",
    "Cyprus",
    "Czech Republic",
    "Denmark",
    "Estonia",
    "Finland",
    "France",
    "Germany",
    "Greece",
    "Hungary",
    "Iceland",
    "Ireland",
    "Italy",
    "Kosovo",
    "Latvia",
    "Liechtenstein",
    "Lithuania",
    "Luxembourg",
    "Malta",
    "Moldova",
    "Monaco",
    "Montenegro",
    "Netherlands",
    "North Macedonia",
    "Norway",
    "Poland",
    "Portugal",
    "Romania",
    "San Marino",
    "Serbia",
    "Slovakia",
    "Slovenia",
    "Spain",
    "Sweden",
    "Switzerland",
    "Ukraine",
    "United Kingdom",
    "Vatican City",
  ],
  "North America": [
    "Antigua and Barbuda",
    "Bahamas",
    "Barbados",
    "Belize",
    "Canada",
    "Costa Rica",
    "Cuba",
    "Dominica",
    "Dominican Republic",
    "El Salvador",
    "Grenada",
    "Guatemala",
    "Haiti",
    "Honduras",
    "Jamaica",
    "Mexico",
    "Nicaragua",
    "Panama",
    "Saint Kitts and Nevis",
    "Saint Lucia",
    "Saint Vincent and the Grenadines",
    "Trinidad and Tobago",
    "United States",
  ],
  "South America": [
    "Argentina",
    "Bolivia",
    "Brazil",
    "Chile",
    "Colombia",
    "Ecuador",
    "Guyana",
    "Paraguay",
    "Peru",
    "Suriname",
    "Uruguay",
    "Venezuela",
  ],
  Oceania: [
    "Australia",
    "Fiji",
    "Kiribati",
    "Marshall Islands",
    "Micronesia",
    "Nauru",
    "New Zealand",
    "Palau",
    "Papua New Guinea",
    "Samoa",
    "Solomon Islands",
    "Tonga",
    "Tuvalu",
    "Vanuatu",
  ],
};

const initialForm = {
  continent: "",
  country: "",
  place_or_hotel: "",
  request_quote: true,
  include_flights: false,
  flight_details: {
    airport_name: "",
    flight_class: "Business",
  },
  preferences: [],
  budget: "",
  adults: 2,
  children: 0,
  travel_month_year: "",
  nights: 5,
  title: "Mr.",
  first_name: "",
  last_name: "",
  email: "",
  phone: "",
  special_requests: "",
};

const steps = [
  { id: 1, label: "Etape 1" },
  { id: 2, label: "Etape 2" },
  { id: 3, label: "Etape 3" },
  { id: 4, label: "Etape 4" },
];

const monthOptions = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

function getStepMissing(step, form) {
  const missing = [];

  if (step === 1) {
    if (!form.continent.trim()) missing.push("Continent");
    if (!form.country.trim()) missing.push("Country");
    if (!form.place_or_hotel.trim()) missing.push("Place to visit or hotel");
    if (form.include_flights && !form.flight_details.airport_name.trim()) missing.push("Airport name");
  }

  if (step === 3) {
    if (!form.first_name.trim()) missing.push("First name");
    if (!form.last_name.trim()) missing.push("Last name");
    if (!form.email.trim()) missing.push("Email");
    if (!form.phone.trim()) missing.push("Phone number");
  }

  if (step === 4) {
    if (!form.budget.trim()) missing.push("Travel budget");
    if (!form.travel_month_year.trim()) missing.push("Travel month and year");
  }

  return missing;
}

function CustomerLeadForm() {
  const [form, setForm] = useState(initialForm);
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [selectedYear, setSelectedYear] = useState("");
  const currentYear = new Date().getFullYear();
  const yearOptions = Array.from({ length: 8 }, (_, i) => String(currentYear + i));

  const selectedPeriodLabel = useMemo(() => {
    if (!selectedMonth && !selectedYear) return "";
    if (selectedMonth && selectedYear) return `${selectedMonth} ${selectedYear}`;
    if (selectedMonth) return `${selectedMonth} ...`;
    return `... ${selectedYear}`;
  }, [selectedMonth, selectedYear]);

  const availableCountries = useMemo(() => {
    if (!form.continent) return [];
    const countries = countriesByContinent[form.continent] || [];
    return [...countries].sort((a, b) => a.localeCompare(b));
  }, [form.continent]);

  const currentStepMissing = useMemo(() => getStepMissing(step, form), [step, form]);
  const allMissing = useMemo(() => [1, 2, 3, 4].flatMap((s) => getStepMissing(s, form)), [form]);
  const isValid = useMemo(() => allMissing.length === 0, [allMissing]);

  const updateField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const togglePreference = (item) => {
    setForm((prev) => {
      const exists = prev.preferences.includes(item);
      return {
        ...prev,
        preferences: exists ? prev.preferences.filter((p) => p !== item) : [...prev.preferences, item],
      };
    });
  };

  const goNext = () => {
    setFeedback(null);
    if (currentStepMissing.length > 0) {
      setFeedback({ type: "error", text: `Please complete: ${currentStepMissing.join(", ")}.` });
      return;
    }
    setStep((prev) => Math.min(prev + 1, 4));
  };

  const goBack = () => {
    setFeedback(null);
    setStep((prev) => Math.max(prev - 1, 1));
  };

  const submitLead = async (event) => {
    event.preventDefault();
    setFeedback(null);

    if (!isValid) {
      setFeedback({ type: "error", text: `Please complete: ${allMissing.join(", ")}.` });
      return;
    }

    try {
      setLoading(true);
      const payload = {
        ...form,
        flight_details: form.include_flights ? form.flight_details : null,
      };
      const res = await api.post("/new-lead", payload);
      setFeedback({ type: "success", text: `Inquiry submitted. Lead score: ${res.data.score}.` });
      setForm(initialForm);
      setSelectedMonth("");
      setSelectedYear("");
      setStep(1);
    } catch (error) {
      if (error?.code === "ECONNABORTED") {
        setFeedback({
          type: "error",
          text: "Request timeout: backend took too long to respond. Check backend logs and LLM/email configuration.",
        });
      } else {
        setFeedback({ type: "error", text: error?.response?.data?.detail || "Submission failed." });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="card">
      <h2>Luxury Travel Inquiry</h2>

      <div className="stepper" aria-label="Form steps">
        {steps.map((item) => (
          <span
            key={item.id}
            className={`step-pill ${step === item.id ? "active" : ""} ${step > item.id ? "done" : ""}`}
          >
            {item.label}
          </span>
        ))}
      </div>

      <form onSubmit={submitLead} className="form-grid">
        {step === 1 && (
          <>
            <label>
              Continent
              <select
                value={form.continent}
                onChange={(e) => {
                  const selectedContinent = e.target.value;
                  setForm((prev) => ({
                    ...prev,
                    continent: selectedContinent,
                    country: "",
                  }));
                }}
                required
              >
                <option value="">Select a continent</option>
                {continentOptions.map((continent) => (
                  <option key={continent} value={continent}>
                    {continent}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Country
              <select
                value={form.country}
                onChange={(e) => updateField("country", e.target.value)}
                disabled={!form.continent}
                required
              >
                <option value="">{form.continent ? "Select a country" : "Select continent first"}</option>
                {availableCountries.map((country) => (
                  <option key={country} value={country}>
                    {country}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Place to visit or hotel
              <input value={form.place_or_hotel} onChange={(e) => updateField("place_or_hotel", e.target.value)} required />
            </label>

            <label>
              Include flights
              <select value={String(form.include_flights)} onChange={(e) => updateField("include_flights", e.target.value === "true")}>
                <option value="false">No</option>
                <option value="true">Yes</option>
              </select>
            </label>

            {form.include_flights && (
              <>
                <label>
                  Airport name
                  <input
                    value={form.flight_details.airport_name}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        flight_details: { ...prev.flight_details, airport_name: e.target.value },
                      }))
                    }
                    required
                  />
                </label>
                <label>
                  Flight class
                  <select
                    value={form.flight_details.flight_class}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        flight_details: { ...prev.flight_details, flight_class: e.target.value },
                      }))
                    }
                  >
                    <option>Economy</option>
                    <option>Premium Economy</option>
                    <option>Business</option>
                    <option>First</option>
                  </select>
                </label>
              </>
            )}
          </>
        )}

        {step === 2 && (
          <fieldset className="full-width">
            <legend>Important preferences</legend>
            <div className="tag-grid">
              {preferenceOptions.map((pref) => (
                <label key={pref} className="tag-option">
                  <input type="checkbox" checked={form.preferences.includes(pref)} onChange={() => togglePreference(pref)} />
                  {pref}
                </label>
              ))}
            </div>
          </fieldset>
        )}

        {step === 3 && (
          <>
            <label>
              Title
              <select value={form.title} onChange={(e) => updateField("title", e.target.value)}>
                <option>Mr.</option>
                <option>Mrs.</option>
                <option>Ms.</option>
              </select>
            </label>

            <label>
              First name
              <input value={form.first_name} onChange={(e) => updateField("first_name", e.target.value)} required />
            </label>

            <label>
              Last name
              <input value={form.last_name} onChange={(e) => updateField("last_name", e.target.value)} required />
            </label>

            <label>
              Email
              <input type="email" value={form.email} onChange={(e) => updateField("email", e.target.value)} required />
            </label>

            <label>
              Phone number
              <input value={form.phone} onChange={(e) => updateField("phone", e.target.value)} required />
            </label>
          </>
        )}

        {step === 4 && (
          <>
            <label>
              Request a quote
              <select value={String(form.request_quote)} onChange={(e) => updateField("request_quote", e.target.value === "true")}>
                <option value="true">Yes</option>
                <option value="false">No</option>
              </select>
            </label>

            <label>
              Travel budget
              <input value={form.budget} onChange={(e) => updateField("budget", e.target.value)} required />
            </label>

            <label>
              Number of adults
              <input type="number" min="1" value={form.adults} onChange={(e) => updateField("adults", Number(e.target.value))} />
            </label>

            <label>
              Number of children
              <input type="number" min="0" value={form.children} onChange={(e) => updateField("children", Number(e.target.value))} />
            </label>

            <label>
              Travel month and year
              <div className="month-year-grid">
                <select
                  value={selectedMonth}
                  onChange={(e) => {
                    const month = e.target.value;
                    setSelectedMonth(month);
                    updateField("travel_month_year", month && selectedYear ? `${month} ${selectedYear}` : "");
                  }}
                  required
                >
                  <option value="">Select month</option>
                  {monthOptions.map((month) => (
                    <option key={month} value={month}>
                      {month}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedYear}
                  onChange={(e) => {
                    const year = e.target.value;
                    setSelectedYear(year);
                    updateField("travel_month_year", selectedMonth && year ? `${selectedMonth} ${year}` : "");
                  }}
                  required
                >
                  <option value="">Select year</option>
                  {yearOptions.map((year) => (
                    <option key={year} value={year}>
                      {year}
                    </option>
                  ))}
                </select>
              </div>
              {selectedPeriodLabel && <p className="selected-period">Selected: {selectedPeriodLabel}</p>}
            </label>

            <label>
              Duration (nights)
              <input type="number" min="1" value={form.nights} onChange={(e) => updateField("nights", Number(e.target.value))} />
            </label>

            <label className="full-width">
              Special requests
              <textarea rows="4" value={form.special_requests} onChange={(e) => updateField("special_requests", e.target.value)} />
            </label>
          </>
        )}

        {feedback && <p className={`${feedback.type === "success" ? "ok" : "err"} full-width`}>{feedback.text}</p>}

        <div className="step-actions full-width">
          {step > 1 && (
            <button type="button" onClick={goBack}>
              Precedent
            </button>
          )}

          {step < 4 && (
            <button type="button" className="active" onClick={goNext}>
              Suivant
            </button>
          )}

          {step === 4 && (
            <button className="active" type="submit" disabled={loading}>
              {loading ? "Submitting..." : "Submit Inquiry"}
            </button>
          )}
        </div>
      </form>
    </section>
  );
}

export default CustomerLeadForm;
