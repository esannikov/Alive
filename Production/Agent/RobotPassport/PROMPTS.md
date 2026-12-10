# ALIVE · робочі промпти для паспорта робота

Замінюйте фрагменти в кутових дужках `<...>` конкретними даними з `brief.json`. Зберігайте кожен промпт, порядок референсів, їхні SHA-256, модель і параметри в `brief.json` або `prompts-manifest.json`.

**Загальне правило для всіх аркушів:** усередині зображень має бути **нуль тексту, цифр, підписів і рамок** (окрім свідомо стилізованої нечитабельної мікротелеметрії на FUI-екранах). Усі заголовки, розміри в мм і підписи верстаються програмно у PDF через `build_passport.py`.

---

## 1. Чистий Turnaround для відео-ШІ (0° / 45° / 90° / 180°)

Вхід: 1 — затверджений майстер-портрет робота (наприклад, `lon017.png`).

```text
Ultra-clean photorealistic 16:9 studio character reference turnaround sheet of the EXACT robot from Reference 1 (<model code, key silhouette invariants, zero added accessories>). Four full-body standing views side by side on one flat seamless neutral warm-grey studio cyclorama with soft natural floor contact shadows, all four aligned to identical crown height and wheel/foot ground line: 0° straight front, 45° front three-quarter, 90° true side profile, 180° straight rear back. Strictly preserve exact exterior panel seam count, visor/sensor geometry, joint finish, and limb proportions across all four views. Neutral diffused studio light, zero text, zero labels, zero dividing lines, zero borders.
```

---

## 2. Масштаб поруч із людьми (Scale & Ergonomics Lineup)

Вхід: 1 — майстер робота, 2 — turnaround `0°/45°/90°/180°`.

```text
Clean studio anthropometric scale comparison on one flat seamless pale-neutral cyclorama floor with subtle horizontal architectural height bands behind (STRICTLY ZERO NUMBERS OR TEXT): from left to right stand <target human 1, exact age & height ratio e.g. 76 cm 18-month-old toddler>, the EXACT robot from References 1–2 (<exact height e.g. 118 cm>), the same robot in its active working posture (<e.g. cradling the toddler with deployed underbelly micro-stabilizers>), and <target human 2, exact age & height ratio e.g. 160 cm teenager>. Lock mathematically honest proportions (verify head size and relative crown heights against the horizontal wall bands: toddler reaches robot waist/mid-torso; robot crown reaches teenager chest/shoulder). Natural soft studio lighting, grounded contact shadows, zero text.
```

---

## 3. Ортогональні креслення тушшю на ватмані (5 видів)

Вхід: 1 — майстер робота (та за потреби чіткий опис/посилання механізму відкриття дверцят й інструментів).

```text
Museum-grade orthographic mechanical engineering drafting sheet on warm archival cream vellum paper (#F7F4EC) with faint 5 mm hairline drafting grid, razor-sharp dark charcoal technical ink linework (#1D242B), cobalt blueprint dashed kinematics lines (#2A5B8C), and subtle warm-copper mechanical accents (#9C6B3B). STRICTLY ZERO TEXT, ZERO LETTERS, ZERO NUMBERS, ZERO CALLOUT BOXES anywhere in the image.
Compose five aligned orthographic views across 16:9:
1. Far left: Front Elevation on datum floor line, showing exact exterior seams, concealed service panel dashed outline, wheels/legs and deployed stabilizers.
2. Center-left: Side Elevation aligned horizontally with Front, showing exact side-flank rear-hinged dashed door, deployed articulated tool arm (<exact stroke & head geometry>), and lower service hatch swing arc in cobalt dashed lines.
3. Top center: Top Plan View inside dashed zero-radius turn circle, showing the open side door arc and tool arm sweep into the hands' working zone.
4. Bottom center: Underside Footprint showing wheels/treads, inductive charge coil in copper ink, and 4-point stabilizer polygon.
5. Far right: Large Horizontal Cross-Section A–A (closed double-wall cross-hatched oval shell — NO head attached above!), showing front thermal/contact pad, dorsal structural spine at rear, central sealed bulkhead, and the EXACT stowed tool mechanism inside its rear-hinged side bay matching the action macro.
```

---

## 4. Загальний і сагітальний розрізи + вибух-схема

Вхід: 1 — майстер робота, 2 — turnaround.

```text
Hyper-detailed industrial design cutaway render on seamless warm-grey studio cyclorama of the EXACT robot from Reference 1. Preserve the outer silhouette and every horizontal panel seam while peeling back half of the outer shell to expose physically plausible aerospace-grade internal engineering: <cast titanium dorsal spine & ring bulkheads aligned to exterior seams, dense cranial compute core (MOAG Memory Disk + CPU under copper micro-fin heatsink, zero empty void), recessed chest diagnostic bay, sealed side utility bays, solid-state battery pack, spherical CMG gyro, sliding tungsten ballast, hub motors and retractable stabilizers>. Zero floating parts, zero glowing sci-fi clichés, photorealistic studio macro lighting, zero text.
```

Для вибух-схеми (`08`): вимагайте **строгого балансу 1:1** (`every removed cover, fastener, battery module and cassette appears exactly once along clean isometric assembly axes — zero duplicate lids or duplicated arms`).

---

## 5. Голова, процесор, оптика й карта сигналів

- **Макро голови (`09`):** показати лише 2 крупні ракурси (¾ передній розріз із процесором/диском пам’яті під мідним радіатором + чиста оптика без фронтальних решіток динаміків; та ¾ задній вид із затилочними мікрогвинтами й боковою вушною капсулою акустики). **Не додавати** міні-смужку облич знизу, щоб не конфліктувати з основною картою виразів.
- **Карта виразів / сигналів (`10`):** одна атомарна сітка `4×3` (`12` однакових за крупністю і світлом портретів голови робота, без тексту). Для роботів серії Лон — суворо фіксована пряма лінія рота без усмішки (`с. 305`).

---

## 6. Грудний відсік (1:1 кришка) та 6-екранний FUI на базі `Station V2`

- **Грудний відсік (`11`):** обов’язково вказати, що знята кришка в руці робота має **ідентичну висоту, ширину й закруглені кути 1:1** із прорізом у корпусі (з матовим карбоновим внутрішнім шаром і магнітними штифтами).
- **6-екранний FUI (`12`):** обов’язково подавати в референси затверджену 3D-модель станції **`Station V2`** (`.local/art-development/station-v2/review/orbit-v2.jpg`) і власний силует робота — заборонено застаріле колесо зі спицями та абстрактних людиноподібних манекенів. Число комірок батареї на екрані має збігатися з числом елементів у нижньому відсіку (наприклад, рівно `6`).

---

## 7. Синхронізація інструмента в дії (`13`) та в укладанні (`14`)

Генеруйте парні листи послідовно, передаючи готовий кадр дії (`13`) як референс для кадру відкритого відсіку (`14`):

```text
Side-by-side photorealistic studio macro of BOTH open side-waist utility bays of the EXACT robot from Reference 1. CRITICAL MECHANICAL SYNC: On the left half (robot's anatomical right flank), the curved side door MUST be hinged at its REAR edge opening backward (matching Reference 2 exactly), and inside the upper bay MUST be neatly docked the EXACT folded 2-stage articulated telescopic arm and tool head from Reference 2 — zero mismatch in hinge side, arm links, or tool shape. On the right half (robot's anatomical left flank), show the sealed opposite bay (<exact sterile/repair kit & flush optical beacon>). Crisp neutral studio light, zero text.
```

---

## 8. Три бойові кіносцени (`ALIVE Cinema Still`, аркуші 19–21)

Кожна з 3 сцен (`16:9`, без тексту й рамок) має **унікальну локацію станції, унікальне освітлення й інший напрямок руху/погляду робота**:

1. **Сцена A (денне житлове світло II рівня):** непостановочна мікродія догляду/роботи з предметом у житловій каюті, зйомка злегка збоку крізь розмитий темний край дверного отвору (*dirty foreground*), `Kodak Vision3 250D`, `65mm T2.0`.
2. **Сцена B (галерея / коридор у русі):** робот котиться/рухається по коридору станції (не дивиться в камеру), виконуючи логістичну чи супровідну дію (наприклад, веде вантажний візок за маячком, `с. 228`).
3. **Сцена C (нічне / технічне світло нижнього рівня):** `Kodak Vision3 500T`, одне тепле практичне джерело `2900K` + природний відсвіт власного екрана/індикації робота, глибокі неперебиті тіні (*negative fill −2.5 stops*), перевірка відкритого сервісного відсіку чи діагностики.
