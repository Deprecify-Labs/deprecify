// Every page, in the order of the menu. `when` says whether this report has anything for it, so a
// report made before a check existed doesn't show an empty page.

import { overview } from "./pages/overview.js";
import { problemsPage } from "./pages/problems.js";
import { historyPage } from "./pages/history.js";
import { packagesPage } from "./pages/packages.js";
import { settingsPage } from "./pages/settings.js";
import { live } from "./store.js";

export const PAGES = {
  overview: { title: "Overview", draw: overview },
  problems: { title: "Problems", draw: problemsPage },
  packages: { title: "Packages", draw: packagesPage },
  history: { title: "History", draw: historyPage },
  settings: { title: "Settings", draw: settingsPage, last: true, when: () => live },
};

export const available = () => Object.entries(PAGES).filter(([, page]) => !page.when || page.when());
