On 2 August 2027 the Moon will cover the Sun for 6 minutes 23 seconds at the point of greatest eclipse, in Egypt. No total eclipse will last longer until 2114. This dataset lists all 11,898 solar eclipses from 2000 BC to AD 3000, as calculated by NASA: the date and time, the type, where it is greatest, how wide the path is and how long the eclipse lasts.

This is a frozen snapshot of a finished NASA catalogue, taken on 23 December 2026.

## What stands out

- **Seven minutes is rare.** Only 44 total eclipses in 5,000 years last longer than that. The 20th century had three, in 1937, 1955 and 1973, after more than 800 years without one. The next is in June 2150.
- **The longest is still to come.** On 16 July 2186 the Sun will be covered for 7 minutes 29 seconds over the Atlantic. The closest rival, in 744 BC, was about two seconds shorter.
- **There is a total eclipse somewhere about every 19 months,** or every 16 if you count hybrid eclipses, which are total along only part of their path. The next one after August 2027 crosses Australia and New Zealand in July 2028.
- **Rings are more common than full cover.** In an annular eclipse the Moon looks too small to hide the Sun and leaves a bright ring. A third of all solar eclipses are annular and about a quarter are total. Annular ones outnumber total ones in every one of the 50 centuries.
- **Every year has at least two solar eclipses, and a few have five.** The last year with five was 1935. The next is 2206.

## Data

### data/eclipses.csv

One row per eclipse, oldest first.

- `catalog_number`, `date`, `year`, `month`, `day`, `year_name`: NASA's number and the date. `year_name` gives the year as historians write it, such as 585 BC.
- `time_td`, `delta_t_seconds`, `date_ut`, `time_ut`: the moment of greatest eclipse in astronomers' time and in Universal Time, which is close to GMT.
- `type`: total, annular, hybrid (total along part of the path, annular along the rest) or partial. `type_code` is NASA's own code.
- `path`: whether the whole width of the shadow lands on the Earth.
- `magnitude`, `gamma`: how much of the Sun is covered, and how squarely the shadow hits the Earth.
- `latitude`, `longitude`, `sun_altitude`, `sun_azimuth`: where the eclipse is greatest, and where the Sun is in the sky there.
- `path_width_km`, `duration_seconds`: how wide the path is and how long the eclipse is total or annular.
- `saros_number`, `saros_position`: the family of similar eclipses it belongs to.

### The three smaller files

- `data/next-total-eclipses.csv`: the 16 total eclipses from 2027 to 2050, with the places NASA names in the path. The three hybrid eclipses in those years, the first in November 2031, are not in it.
- `data/total-eclipses.csv`: the total eclipses on their own, without the hybrids.
- `data/eclipses-by-century.csv`: how many of each type per century.

## Caveats

- **Year 0 exists here.** Years are counted as astronomers do, so 0 is 1 BC and -584 is 585 BC.
- **Two calendars.** Dates up to 4 October 1582 are in the Julian calendar, and later ones in the Gregorian. Software that assumes one calendar throughout will put the older dates out by up to 17 days.
- **Dates can shift by a day.** `date` follows astronomers' time, which was about 13 hours ahead of Universal Time in 2000 BC. The two dates agree for every eclipse from 1600 to 2100. Your local date may still differ.
- **Ancient and far-future places are approximate.** The Earth's spin is not perfectly steady, so nobody knows exactly which side faced the Sun. NASA puts the [typical error](https://eclipse.gsfc.nasa.gov/SEcat5/uncertainty.html) at about 16 degrees of longitude in 2000 BC and 8 degrees in AD 3000.
- **Durations are for one spot,** the point of greatest eclipse. Elsewhere in the path a total eclipse is usually shorter.
- **Blank is not zero.** Partial eclipses have no path or duration, and about 90 total and annular ones only clip the Earth, so they have none either.

## Source and licence

Source: NASA Goddard Space Flight Center, [Five Millennium Catalog of Solar Eclipses](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html), by Fred Espenak and Jean Meeus. The figures come from NASA's [CSV version](https://eclipse.gsfc.nasa.gov/eclipse_besselian_from_mysqldump2.csv), and the places from its [decade tables](https://eclipse.gsfc.nasa.gov/SEdecade/SEdecade2021.html). The file as downloaded is in [`archive/`](https://github.com/datasets/solar-eclipses/tree/main/archive).

Eclipse Predictions by Fred Espenak (NASA's GSFC).

Licence: US public domain, as NASA's work ([NASA's eclipse site says](https://eclipse.gsfc.nasa.gov/SEpubs/copyright.html) its material is not protected by copyright unless noted), with a credit asked for. The catalogue page says: "Permission is freely granted to reproduce this data when accompanied by an acknowledgment", and gives the line above as the wording. Please keep it if you reuse the data. DataHub worked out the Universal Time columns, put the type codes into words and left blanks where NASA writes 0 for no path; NASA does not endorse this copy.

## Upkeep

Frozen: the catalogue is complete and does not change. Every row was checked against NASA's 50 century pages, and the counts by type against NASA's own totals. To rebuild, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
