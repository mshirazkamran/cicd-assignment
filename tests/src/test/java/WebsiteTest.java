import org.junit.jupiter.api.*;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.remote.RemoteWebDriver;

import java.net.URL;

import static org.junit.jupiter.api.Assertions.*;

public class WebsiteTest {

    WebDriver driver;

    @BeforeEach
    public void setUp() throws Exception {

        ChromeOptions options = new ChromeOptions();

        options.addArguments("--headless");
        options.addArguments("--no-sandbox");
        options.addArguments("--disable-dev-shm-usage");

        driver = new RemoteWebDriver(
            new URL("http://selenium:4444"),
            options
        );

        driver.get("http://web:80");
    }

    @Test
    public void testWebsiteTitle() {
        assertEquals("CI/CD Assignment", driver.getTitle());
    }

    @Test
    public void testHeading() {
        String heading = driver.findElement(By.tagName("h1")).getText();
        assertEquals("Cloud Computing Lab Assignment 3", heading);
    }

    @Test
    public void testClickButton() {
        driver.findElement(By.xpath("//button[text()='Click Me']")).click();

        String message = driver.findElement(By.id("message")).getText();

        assertEquals("Hello! CI/CD Pipeline is working.", message);
    }

    @Test
    public void testTextSubmission() {
        driver.findElement(By.id("userInput")).sendKeys("Hello Shiraz");

        driver.findElement(By.xpath("//button[text()='Submit']")).click();

        String output = driver.findElement(By.id("output")).getText();

        assertEquals("Hello Shiraz", output);
    }

    @AfterEach
    public void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }
}
