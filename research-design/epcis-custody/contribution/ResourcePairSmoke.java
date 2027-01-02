import io.openepcis.resources.util.ResourceFinder;
import java.net.URL;
import java.util.List;
public class ResourcePairSmoke {
 public static void main(String[] args) throws Exception {
  List<URL> json=ResourceFinder.searchResource("2.0","json","capture","RentalCustodyPickupReturn");
  List<URL> xml=ResourceFinder.searchResource("2.0","xml","capture","RentalCustodyPickupReturn");
  if(json.size()!=1 || xml.size()!=1 || !ResourceFinder.matching(json.get(0),xml).equals(xml.get(0))) throw new AssertionError("pair discovery");
  if(json.get(0).openStream().readAllBytes().length!=2034 || xml.get(0).openStream().readAllBytes().length!=2218) throw new AssertionError("resource bytes");
  System.out.println("Actual ResourceFinder discovers one JSON fixture, one XML fixture, same-named match, byte lengths 2034 and 2218.");
 }
}
