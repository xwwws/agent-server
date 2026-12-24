from time import sleep



def fn() :
    for idx in [1,2,3]:
        sleep(1)
        yield idx
    sleep(1)


def user_next():
    gen = fn()
    for value in gen:
        print(value)


def main() :
    print("=====start======")
    user_next()
    print("======end=======")

if __name__ == "__main__":
    main()