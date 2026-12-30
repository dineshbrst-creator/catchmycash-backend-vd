# Five aerial moves

Each project starts on frame zero. End frames in the edit manifest are inclusive. The terminal key at normalized time 1 is a boundary. The image count is the number of frames in the project, excluding that extra boundary sample. Playback and camera tracks were generated from the local prior Around Tricity modelVersion 18 structure. Import compatibility and actual image quality need a visual test in your account.

1. Start with E01_Rose_Garden. Drag the .esp into Earth Studio or use File > Import. Confirm 1080 × 1920, 30 fps, 150 frames. Check 0, 75 and 149. Look for the park in Sector 16 near the Sector 17 side. Check texture detail, labels and orientation. Disable any map pins. Test a short render and inspect the attribution at full phone size.
2. Use the KML for scouting only. It contains seven unconnected points. E02 moves across an area between monitoring locations, E03 frames the oval at 30.69085 N, 76.73743 E. E04 starts higher for a deliberate jump in scale after the model cut. E05 shows the river reach, without locating the junction down to a metre.
3. If you need manual cameras, use Manual_keyframes.csv. Heights are metres above the project reference, with approximate local elevation and clearance for orientation. All are north up with zero pan, tilt and roll. Approximate field of view is a framing assumption. Keep the template lens and adjust to actual imagery. For E04 interpolate logarithmic height and move the centre proportionally to altitude so Mohali stays in frame during the rise. Ease in and out. Protect both end holds.
4. If an import fails, export a short 9:16 project with two distinct keyed positions via File > Export. Pass that real example to Claude with the first prompt. You also have full manual camera values.
5. Export E01 through E05 as JPG or PNG sequences. Use one subfolder per shot, matching the file stem exactly. The assembler accepts a numeric suffix and a consistent extension, such as shot_0000.jpg. Keep the KML off. Optional tracking files go outside the image folders. ZIP each image folder separately. Check the counts in Manifest.csv and the first and last frames. Total = 750 aerial frames.
6. Google Earth and imagery provider text must remain legible during each aerial. Place credits clear of Instagram controls when rendering. Check the native credits against the supplied title rectangles and lower captions. An adjustment to the title or caption takes priority over altering the credits.

Official references
https://earth.google.com/studio/docs/the-basics/project-management/
https://earth.google.com/studio/docs/making-animations/rendering/
https://earth.google.com/studio/docs/attribution/
