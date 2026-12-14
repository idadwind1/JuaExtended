/* Print adjusted TrueType outlines in a 1000-unit em for the FontTools build. */
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_OUTLINE_H
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    FT_Library library;
    FT_Face face;
    if (argc != 3 || FT_Init_FreeType(&library) ||
        FT_New_Face(library, argv[1], 0, &face))
        return 1;

    double scale = 1000.0 / face->units_per_EM;
    FT_Pos adjustment = lround(strtod(argv[2], NULL) / scale);
    FT_UInt index;
    FT_ULong code = FT_Get_First_Char(face, &index);
    for (; index; code = FT_Get_Next_Char(face, code, &index)) {
        if (FT_Load_Glyph(face, index, FT_LOAD_NO_SCALE | FT_LOAD_NO_HINTING))
            return 1;
        FT_Outline *outline = &face->glyph->outline;
        if (!outline->n_points)
            continue;
        if (FT_Outline_EmboldenXY(outline, adjustment, adjustment))
            return 1;
        printf("%lu %ld %d %d", code, lround(face->glyph->metrics.horiAdvance * scale),
               outline->n_contours, outline->n_points);
        for (int i = 0; i < outline->n_contours; i++)
            printf(" %d", outline->contours[i]);
        for (int i = 0; i < outline->n_points; i++)
            printf(" %ld %ld %d", lround(outline->points[i].x * scale),
                   lround(outline->points[i].y * scale), outline->tags[i] & 1);
        puts("");
    }
    FT_Done_Face(face);
    FT_Done_FreeType(library);
    return ferror(stdout) != 0;
}
