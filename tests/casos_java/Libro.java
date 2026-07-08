public class Libro {
    private String  titulo;
    private String  autor;
    private int     anio;
    private boolean disponible;

    public Libro(String titulo, String autor, int anio) {
        this.titulo     = titulo;
        this.autor      = autor;
        this.anio       = anio;
        this.disponible = true;
    }
    public String  getTitulo()    { return titulo; }
    public String  getAutor()     { return autor; }
    public int     getAnio()      { return anio; }
    public boolean isDisponible() { return disponible; }
    public void    setDisponible(boolean d) { this.disponible = d; }

    @Override
    public String toString() {
        return "[" + titulo + " | " + autor + " | " + anio
             + " | " + (disponible ? "Disponible" : "Prestado") + "]";
    }
}
