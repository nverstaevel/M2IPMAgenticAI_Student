package fr.m2ipm.clinique.ai;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

/**
 * Un modèle ne connaît pas la date : sans elle, « demain » ou « jeudi » devient une date inventée.
 * C'est l'application qui la lui donne, à la fin du prompt système.
 */
public final class DateDuJour {

    private DateDuJour() {}

    /** Par exemple : « Nous sommes le jeudi 11 mars 2027 (2027-03-11). … » */
    public static String phrase() { return phrase(LocalDate.now()); }

    static String phrase(LocalDate jour) {
        return "\nNous sommes le " + jour.format(DateTimeFormatter.ofPattern("EEEE d MMMM yyyy", Locale.FRANCE)) + " (" + jour
                + "). Calcule à partir de cette date les jours relatifs (« demain », « jeudi »).\n";
    }
}
